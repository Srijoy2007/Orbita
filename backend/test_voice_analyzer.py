
import numpy as np
from ml.voice_stress_analyzer import voice_analyzer
import json
import traceback


def generate_test_audio(duration=3.0, stress_level="low"):
    """Generate synthetic voice-like audio for testing"""
    sample_rate = 22050
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

    if stress_level == "low":
        freq = 200
        audio = 0.3 * np.sin(2 * np.pi * freq * t)
        audio += 0.1 * np.sin(2 * np.pi * freq * 2 * t)

    elif stress_level == "medium":
        freq = 220
        freq_mod = freq + 20 * np.sin(2 * np.pi * 5 * t)
        audio = 0.5 * np.sin(2 * np.pi * freq_mod * t)
        audio += 0.2 * np.sin(2 * np.pi * freq * 2 * t)
        audio += 0.1 * np.sin(2 * np.pi * freq * 3 * t)

    else:  # high stress
        freq = 250
        freq_mod = freq + 40 * np.sin(2 * np.pi * 7 * t)
        audio = 0.7 * np.sin(2 * np.pi * freq_mod * t)

        tremor = 0.2 * np.sin(2 * np.pi * 5 * t)
        audio *= (1 + tremor)

        audio += 0.3 * np.sin(2 * np.pi * freq * 2 * t)
        audio += 0.2 * np.sin(2 * np.pi * freq * 3 * t)
        audio += 0.1 * np.random.randn(len(t))
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = audio / max_val

    return audio.astype(np.float32), sample_rate


def safe_print_indicator(key, value):
    if isinstance(value, (float, int)):
        print(f"  {key}: {value:.2f}")
    elif isinstance(value, np.ndarray):
        print(f"  {key}: array(shape={value.shape})")
    else:
        print(f"  {key}: {value}")


def test_analyzer():
    print("=" * 60)
    print("VOICE STRESS ANALYZER - TEST SUITE")
    print("=" * 60)
    print("\nNote: Audio playback disabled\n")

    stress_levels = ["low", "medium", "high"]
    results_summary = []

    for stress_level in stress_levels:
        print("\n" + "=" * 60)
        print(f"Testing {stress_level.upper()} stress level")
        print("=" * 60)

        audio, sr = generate_test_audio(duration=3.0, stress_level=stress_level)
        print(f"Generated {len(audio) / sr:.1f}s of audio at {sr} Hz")

        print("Analyzing...")

        try:
            indicators = voice_analyzer.analyze_audio_chunk(audio)
            stress_score = voice_analyzer.calculate_stress_score(indicators)
            stress_info = voice_analyzer.get_stress_level_description(stress_score)

            print("\n" + "-" * 60)
            print("RESULTS:")
            print("-" * 60)

            stress_pct = int(stress_score) if stress_score is not None else "N/A"
            print(f"Stress Score: {stress_pct}%")
            print(f"Stress Level: {stress_info.get('level')}")
            print(f"Description: {stress_info.get('description')}")

            print("\nDetailed Indicators:")
            for k, v in indicators.items():
                safe_print_indicator(k, v)

            print("-" * 60)

            passed = (
                stress_level == "low" and stress_score < 40
                or stress_level == "medium" and 30 < stress_score < 70
                or stress_level == "high" and stress_score > 50
            )

            print(" PASS" if passed else "  WARNING: unexpected stress score")

            results_summary.append({
                "level": stress_level,
                "score": stress_score,
                "passed": passed
            })

        except Exception as e:
            print("\n ERROR during analysis")
            traceback.print_exc()
            results_summary.append({
                "level": stress_level,
                "score": None,
                "passed": False,
                "error": str(e)
            })

    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed_count = sum(r["passed"] for r in results_summary)
    for r in results_summary:
        print(
            f"{' PASS' if r['passed'] else ' FAIL'} - "
            f"{r['level'].upper()} : {r.get('score')}"
        )

    print("-" * 60)
    print(f"Total: {passed_count}/{len(results_summary)} passed")

    if passed_count == len(results_summary):
        print("\n ALL TESTS PASSED!")
    else:
        print("\n  Some tests failed")

    print("=" * 60)


if __name__ == "__main__":
    print("\n Starting Voice Stress Analyzer Tests...\n")
    test_analyzer()
    print("\n Testing complete!\n")
