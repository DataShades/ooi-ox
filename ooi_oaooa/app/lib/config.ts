// The public OOI boundary this node presents to (the dashboard + the federation surface).
//
// Defaults to the live dev root. Override with EXPO_PUBLIC_OOI_BASE (e.g. for the Android emulator hitting a
// local dashboard, set it to http://10.0.2.2:8050). A native app makes raw HTTPS, so browser CORS never applies.
export const OOI_BASE: string = process.env.EXPO_PUBLIC_OOI_BASE ?? 'https://dev.opendata.ai';
