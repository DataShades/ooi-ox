// Re-export the native module. On web, it will be resolved to OoiCoreModule.web.ts
// and on native platforms to OoiCoreModule.ts
export { default } from './src/OoiCoreModule';
export * from './src/OoiCore.types';
