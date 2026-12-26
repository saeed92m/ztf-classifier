#!/usr/bin/env python3
"""Apply parser and categorical hardening to the pinned LightGBM source tree.

This script runs after the immutable upstream PR #7366 patch is applied.
It avoids arrays allocated from attacker-controlled declared counts. Parsed
vectors are sized from the actual serialized tokens and then checked.
"""
from __future__ import annotations

import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else "lightgbm")
tree_cpp = root / "src/io/tree.cpp"
gbdt_cpp = root / "src/boosting/gbdt_model_text.cpp"
version_file = root / "python-package/pyproject.toml"


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise SystemExit(
            f"Refusing source edit: expected one match in {path}, found {count}"
        )
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


replace_once(
    tree_cpp,
    "#include <algorithm>\n",
    "#include <algorithm>\n#include <cmath>\n#include <limits>\n",
)

# Dynamic parsing uses only the bytes present in the model string.
replace_once(
    tree_cpp,
    '''  if (key_vals.count("leaf_value")) {
    leaf_value_ = CommonC::StringToArray<double>(key_vals["leaf_value"], num_leaves_);
  } else {
    Log::Fatal("Tree model string format error, should contain leaf_value field");
  }''',
    '''  if (num_leaves_ <= 0) {
    Log::Fatal("Tree model string format error, num_leaves must be positive");
  }
  if (num_cat_ < 0 || num_cat_ > num_leaves_ - 1) {
    Log::Fatal("Tree model string format error, num_cat is out of range");
  }
  if (key_vals.count("leaf_value")) {
    leaf_value_ = CommonC::StringToArray<double>(key_vals["leaf_value"], ' ');
    if (leaf_value_.size() != static_cast<size_t>(num_leaves_)) {
      Log::Fatal("Tree model string format error, wrong leaf_value size");
    }
  } else {
    Log::Fatal("Tree model string format error, should contain leaf_value field");
  }''',
)

replace_once(
    tree_cpp,
    '''  if (key_vals.count("leaf_count")) {
    leaf_count_ = CommonC::StringToArrayFast<int>(key_vals["leaf_count"], num_leaves_);
  } else {
    leaf_count_.resize(num_leaves_);
  }''',
    '''  if (key_vals.count("leaf_count")) {
    leaf_count_ = CommonC::StringToArray<int>(key_vals["leaf_count"], ' ');
    if (leaf_count_.size() != static_cast<size_t>(num_leaves_)) {
      Log::Fatal("Tree model string format error, wrong leaf_count size");
    }
  } else {
    leaf_count_.resize(static_cast<size_t>(num_leaves_));
  }''',
)

replace_once(
    tree_cpp,
    '''  if (key_vals.count("left_child")) {
    left_child_ = CommonC::StringToArrayFast<int>(key_vals["left_child"], num_leaves_ - 1);
  } else {
    Log::Fatal("Tree model string format error, should contain left_child field");
  }

  if (key_vals.count("right_child")) {
    right_child_ = CommonC::StringToArrayFast<int>(key_vals["right_child"], num_leaves_ - 1);
  } else {
    Log::Fatal("Tree model string format error, should contain right_child field");
  }

  if (key_vals.count("split_feature")) {
    split_feature_ = CommonC::StringToArrayFast<int>(key_vals["split_feature"], num_leaves_ - 1);
  } else {
    Log::Fatal("Tree model string format error, should contain split_feature field");
  }''',
    '''  if (key_vals.count("left_child")) {
    left_child_ = CommonC::StringToArray<int>(key_vals["left_child"], ' ');
  } else {
    Log::Fatal("Tree model string format error, should contain left_child field");
  }
  if (left_child_.size() != static_cast<size_t>(num_leaves_ - 1)) {
    Log::Fatal("Tree model string format error, wrong left_child size");
  }

  if (key_vals.count("right_child")) {
    right_child_ = CommonC::StringToArray<int>(key_vals["right_child"], ' ');
  } else {
    Log::Fatal("Tree model string format error, should contain right_child field");
  }
  if (right_child_.size() != static_cast<size_t>(num_leaves_ - 1)) {
    Log::Fatal("Tree model string format error, wrong right_child size");
  }

  if (key_vals.count("split_feature")) {
    split_feature_ = CommonC::StringToArray<int>(key_vals["split_feature"], ' ');
  } else {
    Log::Fatal("Tree model string format error, should contain split_feature field");
  }
  if (split_feature_.size() != static_cast<size_t>(num_leaves_ - 1)) {
    Log::Fatal("Tree model string format error, wrong split_feature size");
  }''',
)

replace_once(
    tree_cpp,
    '''  if (key_vals.count("threshold")) {
    threshold_ = CommonC::StringToArray<double>(key_vals["threshold"], num_leaves_ - 1);
  } else {
    Log::Fatal("Tree model string format error, should contain threshold field");
  }''',
    '''  if (key_vals.count("threshold")) {
    threshold_ = CommonC::StringToArray<double>(key_vals["threshold"], ' ');
  } else {
    Log::Fatal("Tree model string format error, should contain threshold field");
  }
  if (threshold_.size() != static_cast<size_t>(num_leaves_ - 1)) {
    Log::Fatal("Tree model string format error, wrong threshold size");
  }''',
)

replace_once(
    tree_cpp,
    '''  if (key_vals.count("split_gain")) {
    split_gain_ = CommonC::StringToArrayFast<float>(key_vals["split_gain"], num_leaves_ - 1);
  } else {
    split_gain_.resize(num_leaves_ - 1);
  }

  if (key_vals.count("internal_count")) {
    internal_count_ = CommonC::StringToArrayFast<int>(key_vals["internal_count"], num_leaves_ - 1);
  } else {
    internal_count_.resize(num_leaves_ - 1);
  }

  if (key_vals.count("internal_value")) {
    internal_value_ = CommonC::StringToArrayFast<double>(key_vals["internal_value"], num_leaves_ - 1);
  } else {
    internal_value_.resize(num_leaves_ - 1);
  }

  if (key_vals.count("internal_weight")) {
    internal_weight_ = CommonC::StringToArrayFast<double>(key_vals["internal_weight"], num_leaves_ - 1);
  } else {
    internal_weight_.resize(num_leaves_ - 1);
  }

  if (key_vals.count("leaf_weight")) {
    leaf_weight_ = CommonC::StringToArray<double>(key_vals["leaf_weight"], num_leaves_);
  } else {
    leaf_weight_.resize(num_leaves_);
  }

  if (key_vals.count("decision_type")) {
    decision_type_ = CommonC::StringToArrayFast<int8_t>(key_vals["decision_type"], num_leaves_ - 1);
  } else {
    decision_type_ = std::vector<int8_t>(num_leaves_ - 1, 0);
  }''',
    '''  if (key_vals.count("split_gain")) {
    split_gain_ = CommonC::StringToArray<float>(key_vals["split_gain"], ' ');
    if (split_gain_.size() != static_cast<size_t>(num_leaves_ - 1)) {
      Log::Fatal("Tree model string format error, wrong split_gain size");
    }
  } else {
    split_gain_.resize(static_cast<size_t>(num_leaves_ - 1));
  }

  if (key_vals.count("internal_count")) {
    internal_count_ = CommonC::StringToArray<int>(key_vals["internal_count"], ' ');
    if (internal_count_.size() != static_cast<size_t>(num_leaves_ - 1)) {
      Log::Fatal("Tree model string format error, wrong internal_count size");
    }
  } else {
    internal_count_.resize(static_cast<size_t>(num_leaves_ - 1));
  }

  if (key_vals.count("internal_value")) {
    internal_value_ = CommonC::StringToArray<double>(key_vals["internal_value"], ' ');
    if (internal_value_.size() != static_cast<size_t>(num_leaves_ - 1)) {
      Log::Fatal("Tree model string format error, wrong internal_value size");
    }
  } else {
    internal_value_.resize(static_cast<size_t>(num_leaves_ - 1));
  }

  if (key_vals.count("internal_weight")) {
    internal_weight_ = CommonC::StringToArray<double>(key_vals["internal_weight"], ' ');
    if (internal_weight_.size() != static_cast<size_t>(num_leaves_ - 1)) {
      Log::Fatal("Tree model string format error, wrong internal_weight size");
    }
  } else {
    internal_weight_.resize(static_cast<size_t>(num_leaves_ - 1));
  }

  if (key_vals.count("leaf_weight")) {
    leaf_weight_ = CommonC::StringToArray<double>(key_vals["leaf_weight"], ' ');
    if (leaf_weight_.size() != static_cast<size_t>(num_leaves_)) {
      Log::Fatal("Tree model string format error, wrong leaf_weight size");
    }
  } else {
    leaf_weight_.resize(static_cast<size_t>(num_leaves_));
  }

  if (key_vals.count("decision_type")) {
    decision_type_ = CommonC::StringToArray<int8_t>(key_vals["decision_type"], ' ');
    if (decision_type_.size() != static_cast<size_t>(num_leaves_ - 1)) {
      Log::Fatal("Tree model string format error, wrong decision_type size");
    }
  } else {
    decision_type_ = std::vector<int8_t>(static_cast<size_t>(num_leaves_ - 1), 0);
  }''',
)

replace_once(
    tree_cpp,
    '''    if (key_vals.count("leaf_const")) {
      leaf_const_ = Common::StringToArray<double>(key_vals["leaf_const"], num_leaves_);
    } else {
      leaf_const_.resize(num_leaves_);
    }
    std::vector<int> num_feat;
    if (key_vals.count("num_features")) {
      num_feat = Common::StringToArrayFast<int>(key_vals["num_features"], num_leaves_);
    }
    leaf_coeff_.resize(num_leaves_);
    leaf_features_.resize(num_leaves_);
    leaf_features_inner_.resize(num_leaves_);
    if (num_feat.size() > 0) {
      int total_num_feat = 0;
      for (size_t i = 0; i < num_feat.size(); ++i) {
        total_num_feat += num_feat[i];
      }
      std::vector<int> all_leaf_features;
      if (key_vals.count("leaf_features")) {
        all_leaf_features = Common::StringToArrayFast<int>(key_vals["leaf_features"], total_num_feat);
      }
      std::vector<double> all_leaf_coeff;
      if (key_vals.count("leaf_coeff")) {
        all_leaf_coeff = Common::StringToArray<double>(key_vals["leaf_coeff"], total_num_feat);
      }
      int sum_num_feat = 0;
      for (int i = 0; i < num_leaves_; ++i) {
        if (num_feat[i] > 0) {
          if (key_vals.count("leaf_features"))  {
            leaf_features_[i].assign(all_leaf_features.begin() + sum_num_feat, all_leaf_features.begin() + sum_num_feat + num_feat[i]);
          }
          if (key_vals.count("leaf_coeff")) {
            leaf_coeff_[i].assign(all_leaf_coeff.begin() + sum_num_feat, all_leaf_coeff.begin() + sum_num_feat + num_feat[i]);
          }
        }
        sum_num_feat += num_feat[i];
      }
    }''',
    '''    if (key_vals.count("leaf_const")) {
      leaf_const_ = CommonC::StringToArray<double>(key_vals["leaf_const"], ' ');
      if (leaf_const_.size() != static_cast<size_t>(num_leaves_)) {
        Log::Fatal("Tree model string format error, wrong leaf_const size");
      }
    } else {
      leaf_const_.resize(static_cast<size_t>(num_leaves_));
    }
    if (!key_vals.count("num_features")) {
      Log::Fatal("Tree model string format error, linear tree is missing num_features");
    }
    std::vector<int> num_feat =
        CommonC::StringToArray<int>(key_vals["num_features"], ' ');
    if (num_feat.size() != static_cast<size_t>(num_leaves_)) {
      Log::Fatal("Tree model string format error, wrong num_features size");
    }
    leaf_coeff_.resize(static_cast<size_t>(num_leaves_));
    leaf_features_.resize(static_cast<size_t>(num_leaves_));
    leaf_features_inner_.resize(static_cast<size_t>(num_leaves_));

    size_t total_num_feat = 0;
    for (int count : num_feat) {
      if (count < 0 || static_cast<size_t>(count) >
          std::numeric_limits<size_t>::max() - total_num_feat) {
        Log::Fatal("Tree model string format error, invalid linear feature count");
      }
      total_num_feat += static_cast<size_t>(count);
    }
    std::vector<int> all_leaf_features;
    std::vector<double> all_leaf_coeff;
    if (key_vals.count("leaf_features")) {
      all_leaf_features = CommonC::StringToArray<int>(key_vals["leaf_features"], ' ');
      if (all_leaf_features.size() != total_num_feat) {
        Log::Fatal("Tree model string format error, wrong leaf_features size");
      }
    } else if (total_num_feat != 0) {
      Log::Fatal("Tree model string format error, missing leaf_features");
    }
    if (key_vals.count("leaf_coeff")) {
      all_leaf_coeff = CommonC::StringToArray<double>(key_vals["leaf_coeff"], ' ');
      if (all_leaf_coeff.size() != total_num_feat) {
        Log::Fatal("Tree model string format error, wrong leaf_coeff size");
      }
    } else if (total_num_feat != 0) {
      Log::Fatal("Tree model string format error, missing leaf_coeff");
    }
    size_t sum_num_feat = 0;
    for (int i = 0; i < num_leaves_; ++i) {
      const size_t count = static_cast<size_t>(num_feat[i]);
      if (count > 0) {
        if (key_vals.count("leaf_features")) {
          leaf_features_[i].assign(
              all_leaf_features.begin() + sum_num_feat,
              all_leaf_features.begin() + sum_num_feat + count);
        }
        if (key_vals.count("leaf_coeff")) {
          leaf_coeff_[i].assign(
              all_leaf_coeff.begin() + sum_num_feat,
              all_leaf_coeff.begin() + sum_num_feat + count);
        }
      }
      sum_num_feat += count;
    }''',
)

replace_once(
    tree_cpp,
    '''  if (num_cat_ > 0) {
    if (key_vals.count("cat_boundaries")) {
      cat_boundaries_ = CommonC::StringToArrayFast<int>(key_vals["cat_boundaries"], num_cat_ + 1);
    } else {
      Log::Fatal("Tree model should contain cat_boundaries field.");
    }

    if (key_vals.count("cat_threshold")) {
      cat_threshold_ = CommonC::StringToArrayFast<uint32_t>(key_vals["cat_threshold"], cat_boundaries_.back());
    } else {
      Log::Fatal("Tree model should contain cat_threshold field");
    }
  }''',
    '''  if (num_cat_ > 0) {
    if (key_vals.count("cat_boundaries")) {
      cat_boundaries_ = CommonC::StringToArray<int>(key_vals["cat_boundaries"], ' ');
    } else {
      Log::Fatal("Tree model should contain cat_boundaries field.");
    }
    if (cat_boundaries_.size() != static_cast<size_t>(num_cat_ + 1)) {
      Log::Fatal("Tree model string format error, wrong cat_boundaries size");
    }
    if (key_vals.count("cat_threshold")) {
      cat_threshold_ = CommonC::StringToArray<uint32_t>(key_vals["cat_threshold"], ' ');
    } else {
      Log::Fatal("Tree model should contain cat_threshold field");
    }
    if (cat_boundaries_.empty() || cat_boundaries_.front() != 0) {
      Log::Fatal("Tree model string format error, cat_boundaries must start at zero");
    }
    int previous_boundary = 0;
    for (int boundary : cat_boundaries_) {
      if (boundary < previous_boundary ||
          static_cast<size_t>(boundary) > cat_threshold_.size()) {
        Log::Fatal("Tree model string format error, invalid cat_boundaries entry");
      }
      previous_boundary = boundary;
    }
    if (static_cast<size_t>(cat_boundaries_.back()) != cat_threshold_.size()) {
      Log::Fatal("Tree model string format error, cat_threshold size mismatch");
    }
  }''',
)

# The upstream structural gate checks child topology and feature indexes.
# Add the categorical threshold index check to that same fail-closed gate.
replace_once(
    tree_cpp,
    '''    if (split_feature_[i] < 0 || split_feature_[i] >= num_features) {
      Log::Fatal("Tree model string format error, split_feature out of range: %d", split_feature_[i]);
    }
''',
    '''    if (split_feature_[i] < 0 || split_feature_[i] >= num_features) {
      Log::Fatal("Tree model string format error, split_feature out of range: %d", split_feature_[i]);
    }
    if (GetDecisionType(decision_type_[i], kCategoricalMask)) {
      const double category_index = threshold_[i];
      if (!std::isfinite(category_index) || category_index < 0 ||
          std::floor(category_index) != category_index ||
          category_index >= static_cast<double>(num_cat_)) {
        Log::Fatal("Tree model string format error, categorical threshold index out of range");
      }
    }
''',
)

replace_once(
    gbdt_cpp,
    "#include <algorithm>\n",
    "#include <algorithm>\n#include <limits>\n",
)
replace_once(
    gbdt_cpp,
    '''  } else {
    std::vector<size_t> tree_sizes = CommonC::StringToArray<size_t>(key_vals["tree_sizes"].c_str(), ' ');
    std::vector<size_t> tree_boundaries(tree_sizes.size() + 1, 0);
    int num_trees = static_cast<int>(tree_sizes.size());''',
    '''  } else {
    std::vector<size_t> tree_sizes = CommonC::StringToArray<size_t>(key_vals["tree_sizes"].c_str(), ' ');
    const size_t available_tree_bytes = static_cast<size_t>(end - p);
    size_t accumulated_tree_bytes = 0;
    for (size_t tree_size : tree_sizes) {
      if (tree_size == 0 || tree_size > available_tree_bytes - accumulated_tree_bytes) {
        Log::Fatal("Model format error, tree_sizes exceeds the remaining model bytes");
      }
      accumulated_tree_bytes += tree_size;
    }
    if (tree_sizes.size() > static_cast<size_t>(std::numeric_limits<int>::max())) {
      Log::Fatal("Model format error, too many trees");
    }
    std::vector<size_t> tree_boundaries(tree_sizes.size() + 1, 0);
    int num_trees = static_cast<int>(tree_sizes.size());''',
)

replace_once(
    version_file,
    'version = "4.6.0.99"',
    'version = "4.7.0.post1+ztf.1"',
)
replace_once(
    version_file,
    "[tool.scikit-build.cmake]\n",
    "[tool.scikit-build.cmake]\nsource-dir = \"..\"\n",
)

pyproject = version_file.read_text(encoding="utf-8")
if '[tool.scikit-build.cmake]' not in pyproject or 'source-dir = ".."' not in pyproject:
    raise SystemExit("LightGBM build root was not redirected to the repository CMake source directory")

print("Applied LightGBM 4.7.0.post1+ztf.1 parser, categorical, and build-root addenda")
print("Upstream base: 75c0190c70b5bb1508f48622e103482f91ca5758")
print("Upstream PR #7366: a4fdde19fd52b6f9582a771dcb152233a26b103c")
