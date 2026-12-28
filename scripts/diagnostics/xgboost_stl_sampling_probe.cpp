#include <algorithm>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <vector>

// Standalone portability probe for the two C++ sampling primitives used by
// XGBoost v3.2.0 CPU training: std::bernoulli_distribution and std::shuffle.
// This does not train a model or change any project baseline.
namespace {
using RowEngine = std::linear_congruential_engine<
    std::uint64_t, 16807, 0, (std::uint64_t{1} << 63)>;
constexpr std::uint64_t kFnvOffset = 14695981039346656037ULL;
constexpr std::uint64_t kFnvPrime = 1099511628211ULL;

void HashByte(std::uint64_t* hash, std::uint8_t value) {
  *hash ^= value;
  *hash *= kFnvPrime;
}

void HashU32(std::uint64_t* hash, std::uint32_t value) {
  for (unsigned shift = 0; shift < 32; shift += 8) {
    HashByte(hash, static_cast<std::uint8_t>((value >> shift) & 0xffU));
  }
}

template <typename Engine>
std::string FirstValues(std::uint64_t seed) {
  Engine engine{static_cast<typename Engine::result_type>(seed)};
  std::ostringstream out;
  for (int i = 0; i < 8; ++i) {
    if (i != 0) out << ',';
    out << engine();
  }
  return out.str();
}

std::string Hex(std::uint64_t value) {
  std::ostringstream out;
  out << std::hex << std::setw(16) << std::setfill('0') << value;
  return out.str();
}
}  // namespace

int main() {
  constexpr std::uint64_t kSeed = 42;
  constexpr std::size_t kRows = 250000;
  constexpr double kSubsample = 0.85;
  constexpr std::uint32_t kFeatures = 42;

  // Compare the standardized raw engine stream separately from its
  // implementation-defined distribution mapping.
  std::cout << "row_engine_first8=" << FirstValues<RowEngine>(kSeed) << '\n';
  std::cout << "feature_engine_first8="
            << FirstValues<std::mt19937>(kSeed) << '\n';

  RowEngine row_engine{kSeed};
  std::bernoulli_distribution keep_row{kSubsample};
  std::uint64_t row_mask_hash = kFnvOffset;
  std::size_t kept_rows = 0;
  std::ostringstream first_rows;
  for (std::size_t i = 0; i < kRows; ++i) {
    const bool keep = keep_row(row_engine);
    if (keep) ++kept_rows;
    HashByte(&row_mask_hash, keep ? 1U : 0U);
    if (i < 64) first_rows << (keep ? '1' : '0');
  }
  std::cout << "row_mask_fnv1a64=" << Hex(row_mask_hash) << '\n';
  std::cout << "row_kept_count=" << kept_rows << '\n';
  std::cout << "row_first64=" << first_rows.str() << '\n';

  std::vector<std::uint32_t> features(kFeatures);
  std::iota(features.begin(), features.end(), 0U);
  std::mt19937 feature_engine{static_cast<std::mt19937::result_type>(kSeed)};
  std::shuffle(features.begin(), features.end(), feature_engine);
  std::uint64_t feature_hash = kFnvOffset;
  std::ostringstream feature_order;
  for (std::size_t i = 0; i < features.size(); ++i) {
    if (i != 0) feature_order << ',';
    feature_order << features[i];
    HashU32(&feature_hash, features[i]);
  }
  std::cout << "feature_permutation=" << feature_order.str() << '\n';
  std::cout << "feature_permutation_fnv1a64=" << Hex(feature_hash) << '\n';

#if defined(_MSC_VER)
  std::cout << "compiler=MSVC_" << _MSC_VER << '\n';
#elif defined(__clang__)
  std::cout << "compiler=Clang_" << __clang_version__ << '\n';
#elif defined(__GNUC__)
  std::cout << "compiler=GCC_" << __VERSION__ << '\n';
#else
  std::cout << "compiler=unknown\n";
#endif
#if defined(_MSVC_STL_VERSION)
  std::cout << "standard_library=MSVC_STL_" << _MSVC_STL_VERSION << '\n';
#elif defined(__GLIBCXX__)
  std::cout << "standard_library=libstdcxx_" << __GLIBCXX__ << '\n';
#elif defined(_LIBCPP_VERSION)
  std::cout << "standard_library=libcxx_" << _LIBCPP_VERSION << '\n';
#else
  std::cout << "standard_library=unknown\n";
#endif
  return 0;
}
