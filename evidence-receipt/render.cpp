#include <cassert>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

std::string esc(const std::string& s) {
  std::string out;
  for (char c : s) switch (c) {
    case '&': out += "&amp;"; break;
    case '<': out += "&lt;"; break;
    case '>': out += "&gt;"; break;
    case '"': out += "&quot;"; break;
    default: out += c;
  }
  return out;
}
std::string file(const char* path) {
  std::ifstream s(path, std::ios::binary);
  if (!s) throw std::runtime_error(std::string("Missing: ") + path);
  return {std::istreambuf_iterator<char>(s), std::istreambuf_iterator<char>()};
}
void replace(std::string& page, const std::string& token, const std::string& content) {
  const auto at = page.find(token);
  if (at == std::string::npos || page.find(token, at + 1) != std::string::npos)
    throw std::runtime_error("Template marker missing or repeated");
  page.replace(at, token.size(), content);
}
int main() {
  try {
    std::istringstream data(file("rows.tsv"));
    std::string line; std::getline(data, line);
    std::ostringstream rows;
    rows << std::setprecision(15);
    std::set<std::string> ids;
    std::ostringstream options;
    double last = INFINITY;
    while (std::getline(data, line)) {
      std::istringstream fields(line);
      std::vector<std::string> f;
      std::string part;
      while (std::getline(fields, part, '\t')) f.push_back(part);
      if (f.size() != 6 || f[0].empty() || f[0].find_first_not_of("0123456789") != std::string::npos || !ids.insert(f[0]).second) throw std::runtime_error("Invalid or repeated row");
      const double count = std::stod(f[3]), meters = std::stod(f[4]), score = std::stod(f[5]);
      if (!std::isfinite(count) || !std::isfinite(meters) || !std::isfinite(score) ||
          count < 0 || meters < 0 || score > last || std::abs(count / (meters + 50) - score) > 0.000001)
        throw std::runtime_error("Archived row does not reproduce the notebook formula");
      last = score;
      options << "<option value=\"" << f[0] << "\">" << esc(f[1]) << "</option>\n";
      rows << "<tr data-id=\"" << f[0] << "\" data-count=\"" << count << "\" data-distance=\"" << meters
           << "\" data-archived=\"" << std::fixed << std::setprecision(6) << score << "\">"
           << "<th scope=\"row\">" << esc(f[1]) << "<small>" << esc(f[2]) << "</small></th>"
           << "<td>" << std::setprecision(0) << count << "</td><td>" << std::setprecision(2) << meters
           << "</td><td class=\"proxy\">" << std::setprecision(3) << score << "</td></tr>\n";
      rows.unsetf(std::ios::floatfield);
      rows << std::setprecision(15);
    }
    if (ids.size() != 10) throw std::runtime_error("Expected ten archived rows");
    auto html = file("shell.html");
    replace(html, "{{CSS}}", file("receipt.css"));
    replace(html, "{{ROWS}}", rows.str());
    replace(html, "{{OPTIONS_A}}", options.str());
    replace(html, "{{OPTIONS_B}}", options.str());
    replace(html, "{{COMPARE_JS}}", file("compare.js"));
    replace(html, "{{JS}}", file("receipt.js"));
    std::ofstream out("index.html", std::ios::binary);
    out << html;
    if (!out) throw std::runtime_error("Unable to write index.html");
  } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
