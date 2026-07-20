import { registerWebModule, NativeModule } from 'expo';

// OoiCoreModule is not available on the web platform.
class OoiCoreModule extends NativeModule<{}> {}

export default registerWebModule(OoiCoreModule, 'OoiCoreModule');
