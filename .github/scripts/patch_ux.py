"""CI-only UX patches for PhoneClaw builds.

Applied by .github/workflows/build-ipa.yml before xcodebuild. Every patch is an
exact-match replacement that must hit exactly one anchor; a miss aborts the build
so a half-patched binary is never shipped.
"""

import pathlib
import sys


def patch(path, old, new, label):
    p = pathlib.Path(path)
    s = p.read_text()
    n = s.count(old)
    if n != 1:
        sys.exit("patch anchor '%s' matched %d times in %s" % (label, n, path))
    p.write_text(s.replace(old, new))
    print("patched %s -> %s" % (label, path))


cv_old = """        return Button(action: style.action) {
            Image(systemName: style.icon)
                .font(.system(size: iconSize, weight: .regular))
                .foregroundStyle(style.fgColor)
                .symbolReplaceTransition()
                .opacity(iconOpacity)
                .frame(width: UIScale.chipDiameter, height: UIScale.chipDiameter)
                .background(style.bgColor, in: Circle())
        }"""

cv_new = """        return Button(action: style.action) {
            if style.icon == "arrow.up" {
                // send state: icon + visible word, so the send affordance is never missed
                HStack(spacing: 4) {
                    Image(systemName: style.icon)
                        .font(.system(size: iconSize, weight: .regular))
                    Text(tr("发送", "Send"))
                        .font(.system(size: 14, weight: .semibold))
                }
                .foregroundStyle(style.fgColor)
                .padding(.horizontal, 12)
                .frame(height: UIScale.chipDiameter)
                .background(style.bgColor, in: Capsule())
            } else {
                Image(systemName: style.icon)
                    .font(.system(size: iconSize, weight: .regular))
                    .foregroundStyle(style.fgColor)
                    .symbolReplaceTransition()
                    .opacity(iconOpacity)
                    .frame(width: UIScale.chipDiameter, height: UIScale.chipDiameter)
                    .background(style.bgColor, in: Circle())
            }
        }"""

zh_old = '"模型未加载，请先在配置页下载并加载模型。",'
zh_new = '"模型未加载 · 点右上角齿轮 → 模型设置 → 下载并加载 E2B 模型。",'
en_old = '"Model not loaded. Please download and load a model from the configuration page first."'
en_new = '"Model not loaded · tap the gear at top right → Model settings → download and load E2B."'

patch("UI/ContentView.swift", cv_old, cv_new, "send-button")
patch("LLM/Core/InferenceService.swift", zh_old, zh_new, "model-hint-zh")
patch("LLM/Core/InferenceService.swift", en_old, en_new, "model-hint-en")
