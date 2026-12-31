// Independent direct test: two-bit lanes, popcount of unequal symbols.
#include <algorithm>
#include <bit>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>

static int reject(const char *reason) {
    std::cout << "{\"status\":\"" << reason << "\"}\n";
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    const std::string arg(argv[2]);
    if (arg.empty() || arg.size() > 3 || arg.front() == '0' ||
        arg.find_first_not_of("0123456789") != std::string::npos) return 2;
    const int want = std::stoi(arg);
    if (want > 555) return reject("BUDGET");
    std::ifstream in(argv[1], std::ios::binary);
    if (!in) return 2;
    std::vector<unsigned> centers;
    std::string line;
    while (std::getline(in, line)) {
        if (in.eof() || line.size() != 10) return reject("FORMAT");
        unsigned w = 0;
        for (const char c : line) {
            if (c < '0' || c > '2') return reject("FORMAT");
            w = (w << 2) | (c - '0');
        }
        centers.push_back(w);
    }
    if (in.bad()) return 2;
    if (centers.empty()) return reject("FORMAT");
    if (static_cast<int>(centers.size()) != want) return reject("COUNT");
    std::sort(centers.begin(), centers.end());
    if (std::adjacent_find(centers.begin(), centers.end()) != centers.end())
        return reject("DUPLICATE");

    int holes = 0;
    std::string first = "null";
    for (unsigned k = 0; k != 59049; ++k) {
        unsigned x = 0;
        for (unsigned y = k, i = 0; i != 10; ++i, y /= 3)
            x |= (y % 3) << (2*i);
        bool found = false;
        for (unsigned c : centers) {
            const unsigned v = x ^ c;
            if (std::popcount((v | (v >> 1)) & 0x55555u) <= 2) {
                found = true;
                break;
            }
        }
        if (!found && ++holes == 1) {
            first = "\"";
            for (int i = 9; i >= 0; --i)
                first += static_cast<char>('0' + ((x >> (2*i)) & 3u));
            first += '"';
        }
    }
    std::cout << "{\"status\":\"" << (holes ? "UNCOVERED" : "OK")
              << "\",\"size\":" << want << ",\"holes\":" << holes
              << ",\"first\":" << first << ",\"improves_555\":" << std::boolalpha
              << (holes == 0 && want < 555) << "}\n";
    return holes ? 1 : 0;
}
