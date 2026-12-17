#include <algorithm>

#ifdef _WIN32
#define TF_EXPORT extern "C" __declspec(dllexport)
#else
#define TF_EXPORT extern "C" __attribute__((visibility("default")))
#endif

// Native C++ scoring function called from Python using ctypes.
TF_EXPORT double taskflow_priority_score(int days_left, int importance,
                                         int complexity, double hours_remaining) {
    const int d = std::max(days_left, 0);
    const int imp = std::clamp(importance, 1, 5);
    const int cmp = std::clamp(complexity, 1, 5);
    const double hrs = std::clamp(hours_remaining, 0.0, 1000.0);
    const double urgency = 35.0 / (1.0 + static_cast<double>(d));
    const double importance_score = imp * 10.0;
    const double complexity_score = cmp * 2.0;
    const double workload_score = std::min(hrs, 20.0) * 0.4;
    return std::clamp(urgency + importance_score + complexity_score + workload_score, 0.0, 100.0);
}
