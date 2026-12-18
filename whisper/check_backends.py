"""Fail the image build if a speech-to-text backend no longer loads.

wyoming-faster-whisper only finds out at runtime whether a backend works, and
FunASR records its import errors instead of raising them, so a dependency bump
that breaks a backend still builds. Run as the last install step.
"""

import funasr
from funasr.register import tables

# FunASR imports every model module when it is imported and skips the ones that
# fail, then only says "<model> is not registered" when that model is loaded.
# These are the model classes behind SenseVoice (the default for zh/yue/ja/ko),
# Paraformer and Fun-ASR-Nano, which custom_model_type "funasr" can select.
FUNASR_MODELS = {"SenseVoiceSmall", "Paraformer", "FunASRNano"}

missing = FUNASR_MODELS - set(tables.model_classes)
if missing:
    for module, error in sorted(funasr.get_import_errors().items()):
        # Missing optional packages are expected (FunASR ships models whose
        # dependencies it does not declare); anything else is the likely cause.
        if not error.startswith("ModuleNotFoundError"):
            print(f"{module}: {error}")
    raise SystemExit(f"FunASR models not registered: {', '.join(sorted(missing))}")

# The modules wyoming-faster-whisper loads for each backend, so a change in a
# library's API fails here rather than when a user selects that backend.
# pylint: disable=wrong-import-position,unused-import
import wyoming_faster_whisper.faster_whisper_handler  # noqa: E402,F401
import wyoming_faster_whisper.funasr_handler  # noqa: E402,F401
import wyoming_faster_whisper.onnx_asr_handler  # noqa: E402,F401
import wyoming_faster_whisper.qwen3_asr_handler  # noqa: E402,F401
import wyoming_faster_whisper.sherpa_handler  # noqa: E402,F401
import wyoming_faster_whisper.transformers_whisper  # noqa: E402,F401

# transformers loads model code lazily; this imports Whisper's.
from transformers import WhisperForConditionalGeneration  # noqa: E402,F401

print("All speech-to-text backends load")
