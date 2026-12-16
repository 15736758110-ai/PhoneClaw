"""CI-only: compile out the iOS 27 FoundationModels backend.

Runner images top out at Xcode 26.3 (iOS 26.2 SDK), which has `FoundationModels`
but not the iOS 27 additions this repo uses (`GenerationOptions.ToolCallingMode`,
`ContextOptions`, `LanguageModelSession.Profile`, `LanguageModelExecutor`,
`LanguageModelCapabilities`, `Transcript.Segment.attachment`, ...). Those symbols
cannot be shimmed: the call sites pass new initializer arguments.

So we switch the per-file compile gate from `canImport(FoundationModels)` to a
flag that CI never defines (`PC_IOS27_FM`). The whole iOS 27 backend then drops
out of the build, while `FoundationModelsCatalog.systemModelID` and the skill
router value types stay available, so no call site breaks. On a machine with the
iOS 27 SDK, build with `-DPC_IOS27_FM` (OTHER_SWIFT_FLAGS) to get it back.

Idempotent: a file with no remaining `canImport(FoundationModels)` gate is
skipped, so re-running the step is harmless.
"""

import pathlib
import sys

TARGETS = [
    "LLM/Backends/FoundationModels/IOS27FoundationModelsCatalog.swift",
    "LLM/Backends/FoundationModels/IOS27FoundationModelsInferenceService.swift",
    "Agent/Engine/IOS27FoundationSkillRouter.swift",
    "LLM/Backends/Remote/RemoteInferenceService.swift",
    "Agent/AgentEngine.swift",
]

OLD = "#if canImport(FoundationModels)"
NEW = "#if PC_IOS27_FM"

switched = 0
for rel in TARGETS:
    p = pathlib.Path(rel)
    if not p.exists():
        sys.exit("missing expected source file: %s" % rel)
    s = p.read_text()
    n = s.count(OLD)
    if n == 0:
        print("already gated: %s" % rel)
        continue
    p.write_text(s.replace(OLD, NEW))
    switched += n
    print("gated %s (%d block(s))" % (rel, n))

print("iOS 27 FoundationModels gates switched:", switched)
