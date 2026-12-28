"""Fetch and analyze two official Open Data sources, with no commercial ratings or live wait claims."""
import argparse,hashlib,json,math,subprocess,urllib.parse
from datetime import datetime,timezone
from decimal import Decimal, InvalidOperation
import re
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree
MTA="https://data.ny.gov/resource/ak4z-sape.json"
DOHMH="https://data.cityofnewyork.us/resource/43nn-pn8j.json"
MTA_QUERY={'$select':'station_complex_id,station_complex,latitude,longitude,sum(ridership) as total_ridership,count(*) as month_rows','$where':"month >= '2020-01-01T00:00:00' AND month < '2025-01-01T00:00:00' AND latitude IS NOT NULL AND longitude IS NOT NULL",'$group':'station_complex_id,station_complex,latitude,longitude','$order':'station_complex_id,station_complex,latitude,longitude','$limit':5000}
RESTAURANT_QUERY={'$select':'camis,dba,boro,zipcode,cuisine_description,latitude,longitude,max(inspection_date) as latest_inspection','$where':"latitude IS NOT NULL AND longitude IS NOT NULL AND latitude >= 40.49 AND latitude <= 40.92 AND longitude >= -74.26 AND longitude <= -73.70 AND dba IS NOT NULL AND camis IS NOT NULL AND inspection_date >= '2023-01-01T00:00:00'",'$group':'camis,dba,boro,zipcode,cuisine_description,latitude,longitude','$order':'camis,latest_inspection DESC,dba,boro,zipcode,cuisine_description,latitude,longitude','$limit':50000}
URLS={"mta":MTA+"?"+urllib.parse.urlencode(MTA_QUERY),"restaurants":DOHMH+"?"+urllib.parse.urlencode(RESTAURANT_QUERY)}
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError(f"duplicate JSON key: {key}")
        result[key]=value
    return result

def reject_constant(value):
    raise ValueError(f"nonstandard JSON constant: {value}")

def strict_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"),object_pairs_hook=unique_object,parse_constant=reject_constant)

def read_array(path,limit,required=()):
    d=strict_json(path)
    if not isinstance(d,list) or not d or len(d)>=limit or not all(isinstance(r,dict) for r in d):
        raise ValueError(f"{path}: invalid/empty/truncated API response")
    for i,row in enumerate(d):
        missing=[key for key in required if key not in row or row[key] is None]
        if missing:raise ValueError(f"{path}: row {i+1} missing required fields: {', '.join(sorted(missing))}")
    return pd.DataFrame(d)
MTA_REQUIRED=set(MTA_QUERY["$group"].split(","))|{"total_ridership","month_rows"}
RESTAURANT_REQUIRED={"camis","dba","boro","latitude","longitude","latest_inspection"}

def canonical_id(value,field):
    if isinstance(value,bool) or not isinstance(value,(str,int)) or not re.fullmatch(r"[0-9]+",str(value)):
        raise ValueError(f"invalid {field}")
    # Normalize provider string and integer forms, including leading zeroes.
    return str(int(value))

def exact_count(value,field,maximum=None):
    if isinstance(value,bool):raise ValueError(f"invalid {field}")
    try: number=Decimal(str(value))
    except (InvalidOperation,ValueError):raise ValueError(f"invalid {field}") from None
    if not number.is_finite() or number<0 or number!=number.to_integral_value() or (maximum is not None and number>maximum):
        raise ValueError(f"invalid {field}")
    return int(number)

def inspection_timestamp(value):
    if not isinstance(value,str):raise ValueError("invalid latest_inspection")
    try: value=datetime.fromisoformat(value)
    except ValueError:raise ValueError("invalid latest_inspection") from None
    if value.tzinfo is not None or value<datetime(2023,1,1):
        raise ValueError("latest_inspection outside declared source query")
    return value

def load(directory):
    d=Path(directory)
    mta=read_array(d/"mta.json",MTA_QUERY["$limit"],MTA_REQUIRED)
    rest=read_array(d/"restaurants.json",RESTAURANT_QUERY["$limit"],RESTAURANT_REQUIRED)
    # Optional provider fields may be omitted when null; never manufacture values.
    rest=rest.reindex(columns=list(dict.fromkeys([*rest.columns,"zipcode","cuisine_description"])))
    for frame,req in ((mta,set(MTA_QUERY["$group"].split(","))|{"total_ridership","month_rows"}),(rest,set(RESTAURANT_QUERY["$group"].split(","))|{"latest_inspection"})):
        if not req<=set(frame.columns):raise ValueError("Missing source columns: "+str(sorted(req-set(frame.columns))))
        for col in ("latitude","longitude"):
            frame[col]=pd.to_numeric(frame[col],errors="raise")
            if not np.isfinite(frame[col]).all():raise ValueError("nonfinite geocodes")
        if not (frame.latitude.between(40.49,40.92)&frame.longitude.between(-74.26,-73.70)).all():raise ValueError("coordinate outside declared NYC bounding box")
    for frame,ident,title in ((mta,"station_complex_id","station_complex"),(rest,"camis","dba")):
        frame[ident]=frame[ident].map(lambda value:canonical_id(value,ident))
        if not frame[title].map(lambda value:isinstance(value,str) and bool(value.strip())).all():
            raise ValueError(f"invalid {title}")
    if not rest.boro.map(lambda value:isinstance(value,str) and bool(value.strip())).all():
        raise ValueError("invalid boro")
    if mta.station_complex_id.duplicated().any() or mta[["latitude","longitude"]].duplicated().any():raise ValueError("ambiguous station ID or location, review source before computing nearest neighbor")
    max_count=np.iinfo(np.int64).max
    counts=[exact_count(value,"total_ridership",max_count) for value in mta.total_ridership]
    if sum(counts)>max_count:raise ValueError("ridership total overflows int64")
    mta["total_ridership"]=counts
    months=[exact_count(value,"month_rows",60) for value in mta.month_rows]
    if any(value<1 for value in months):raise ValueError("invalid month_rows")
    mta["month_rows"]=months
    # One public inspection permit, not every individual inspection/violation or chain.
    # Source query groups rows by address/name/cuisine/geocode and last inspection.
    latest=pd.to_datetime(rest.latest_inspection.map(inspection_timestamp),errors="raise")
    rest=rest.assign(latest_ts=latest).sort_values(["camis","latest_ts"],ascending=[True,False])
    ties=rest[rest.latest_ts.eq(rest.groupby("camis").latest_ts.transform("max"))]
    ambiguous=set(ties.loc[ties.camis.duplicated(keep=False),"camis"])
    n0=len(rest);rest=rest.loc[~rest.camis.isin(ambiguous)].drop_duplicates("camis",keep="first").copy()
    if rest.empty:raise ValueError("No unambiguous restaurant inspections")
    return mta.sort_values("station_complex_id").reset_index(drop=True),rest.sort_values("camis").reset_index(drop=True),{"source_restaurant_rows":n0,"ambiguous_latest_permits_excluded":len(ambiguous)}
def source_hashes(directory):
    return {name:digest(Path(directory)/(name+".json")) for name in URLS}

def verify_receipt(directory,required=True):
    path=Path(directory)/"source-receipt.json"
    actual=source_hashes(directory)
    if not path.exists():
        if required:raise FileNotFoundError(f"{path}: missing snapshot receipt")
        return actual,False
    receipt=strict_json(path)
    if not isinstance(receipt,dict) or receipt.get("urls")!=URLS:
        raise ValueError("snapshot receipt query mismatch")
    if receipt.get("sha256")!=actual:
        raise ValueError("snapshot receipt SHA-256 mismatch")
    try: observed=datetime.fromisoformat(receipt["retrieved_utc"])
    except (TypeError,KeyError,ValueError):raise ValueError("invalid receipt retrieval timestamp") from None
    if observed.tzinfo is None or observed.utcoffset()!=timezone.utc.utcoffset(observed):
        raise ValueError("receipt retrieval timestamp must be UTC")
    return actual,True

def analyze(directory,*,require_receipt=True):
    d=Path(directory);hashes,verified=verify_receipt(d,require_receipt)
    m,r,quality=load(d)
    if source_hashes(d)!=hashes:raise ValueError("snapshot changed during analysis")
    tree=BallTree(np.radians(m[["latitude","longitude"]].to_numpy()),metric="haversine")
    dist,inds=tree.query(np.radians(r[["latitude","longitude"]].to_numpy()),k=1)
    # Same dimensions/formula as archived notebook; an accessibility proxy only.
    joined=r[["camis","dba","boro","cuisine_description","latitude","longitude","latest_inspection"]].copy()
    joined["station_complex_id"]=m.iloc[inds[:,0]].station_complex_id.to_numpy()
    joined["station_complex"]=m.iloc[inds[:,0]].station_complex.to_numpy()
    joined["distance_m"]=dist[:,0]*6371000
    joined["total_ridership"]=m.iloc[inds[:,0]].total_ridership.to_numpy()
    joined["month_rows"]=m.iloc[inds[:,0]].month_rows.to_numpy()
    joined["accessibility_proxy"]=joined.total_ridership/(joined.distance_m+50)
    ranked=joined.groupby(["station_complex_id","station_complex"],as_index=False).agg(restaurants=("camis","count"),total_proxy=("accessibility_proxy","sum")).sort_values(["total_proxy","station_complex_id"],ascending=[False,True])
    result={"source_sha256":hashes,"source_receipt_verified":verified,"provider_urls":URLS,"ridership_period":"2020-01 through 2024-12 (as-published monthly estimates; not same-day/live)","restaurant_selection":"latest inspection row per permit from public rows with inspection date >=2023, retrieved snapshot; not current open-business status","station_groups":len(m),"station_month_rows":int(m.month_rows.sum()),"station_groups_full_60_rows":int((m.month_rows==60).sum()),"total_entries_reported":int(m.total_ridership.sum()),"restaurants":len(joined),"quality":quality,"restaurants_over_1000m":int((joined.distance_m>1000).sum()),"restaurants_over_2000m":int((joined.distance_m>2000).sum()),"restaurants_matched_partial_month_rows":int((joined.month_rows<60).sum()),"inspection_date_range":[str(joined.latest_inspection.min()),str(joined.latest_inspection.max())],"assigned_station_groups":len(ranked),"top_stations_by_summed_accessibility_proxy":ranked.head(10).to_dict(orient="records"),"formula":"station's reported entries / (straight-line distance meters + 50). Not restaurant footfall, demand, walk distance, wait time, price, rating or supervised target.","dataset_status":"official-source rebuild, not historical Kaggle replay"}
    return result,joined,ranked
def fetch(directory):
    d=Path(directory)
    if d.exists() or d.is_symlink():raise FileExistsError(f"Refusing to overwrite snapshot directory {d}; choose new directory")
    d.parent.mkdir(parents=True,exist_ok=True)
    # Fetch both responses, validate their schemas, and create the receipt
    # in a temporary sibling. A failed request must not expose half a snapshot.
    with TemporaryDirectory(prefix=".snapshot-",dir=d.parent) as temp:
        stage=Path(temp)/"snapshot";stage.mkdir()
        for name,url in URLS.items():
            target=stage/(name+".json")
            subprocess.run(["curl","--fail","--silent","--show-error","--location","--max-time","300",url,"--output",str(target)],check=True)
            read_array(target,MTA_QUERY["$limit"] if name=="mta" else RESTAURANT_QUERY["$limit"])
        load(stage)
        receipt={"retrieved_utc":datetime.now(timezone.utc).isoformat(),"urls":URLS,"sha256":source_hashes(stage)}
        (stage/"source-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
        verify_receipt(stage)
        if d.exists() or d.is_symlink():raise FileExistsError(f"Snapshot target appeared during fetch: {d}")
        stage.rename(d)
def write_outputs(directory,summary,joined,ranked):
    d=Path(directory)
    if d.exists() or d.is_symlink():raise FileExistsError(f"Refusing to overwrite output directory {d}; choose new directory")
    d.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix=".analysis-",dir=d.parent) as temp:
        stage=Path(temp)/"outputs";stage.mkdir()
        (stage/"summary.json").write_text(summary,encoding="utf-8")
        joined.to_csv(stage/"matched_inspection_permits.csv",index=False)
        ranked.to_csv(stage/"station_proxy.csv",index=False)
        if d.exists() or d.is_symlink():raise FileExistsError(f"Output target appeared during analysis: {d}")
        stage.rename(d)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["fetch","analyze"]);p.add_argument("--data-dir",type=Path,required=True);p.add_argument("--output-dir",type=Path);p.add_argument("--allow-unreceipted",action="store_true",help="allow local raw files without provenance receipt; mismatched receipts always fail")
    a=p.parse_args()
    if a.action=="fetch":fetch(a.data_dir);return
    result,j,r=analyze(a.data_dir,require_receipt=not a.allow_unreceipted)
    s=json.dumps(result,indent=2,allow_nan=False)+"\n";print(s)
    if a.output_dir:
        write_outputs(a.output_dir,s,j,r)
if __name__=="__main__":main()
