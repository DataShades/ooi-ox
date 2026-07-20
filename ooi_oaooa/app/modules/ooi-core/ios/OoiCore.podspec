Pod::Spec.new do |s|
  s.name           = 'OoiCore'
  s.version        = '0.1.0'
  s.summary        = 'OaOooa Rust conformance core (uniffi) native module'
  s.description    = 'On-device VDF grounding + seed-anchor fold + CX moment-seal via the frozen OOI Rust core.'
  s.author         = 'Steven De Costa'
  s.homepage       = 'https://github.com/starl3n/ooi-oaooa'
  s.platforms      = { :ios => '16.4' }
  s.source         = { git: '' }
  s.static_framework = true

  s.dependency 'ExpoModulesCore'

  # SWIFT_INCLUDE_PATHS makes the uniffi C FFI an importable Clang module (`import ooi_coreFFI`) for the
  # generated Swift. Static-library XCFrameworks don't auto-expose their embedded modulemap, so we expose it
  # from the pod: generated/module.modulemap declares `module ooi_coreFFI { header "ooi_coreFFI.h" }`.
  s.pod_target_xcconfig = {
    'DEFINES_MODULE' => 'YES',
    'SWIFT_INCLUDE_PATHS' => '$(PODS_TARGET_SRCROOT)/generated',
  }

  # The Rust static lib (single arch for this build), placed by scripts/ooi-build-native.sh during EAS prebuild
  # (macOS only). vendored_libraries links it reliably -- CocoaPods sets -looi_core + the library search path.
  s.vendored_libraries = 'libooi_core.a'

  # The Expo module Swift + the uniffi-generated Swift; the FFI header/modulemap are preserved module files.
  s.source_files = "*.swift", "generated/ooi_core.swift"
  s.preserve_paths = "generated/module.modulemap", "generated/ooi_coreFFI.h"
end
