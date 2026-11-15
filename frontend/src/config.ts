import { Platform } from "react-native";

// Android emulators reach the host machine at 10.0.2.2. For a physical phone set EXPO_PUBLIC_API_URL
// to your computer's LAN address, e.g. http://192.168.1.20:8000
const fallback = Platform.OS === "android" ? "http://10.0.2.2:8000" : "http://localhost:8000";
export const API_URL: string = process.env.EXPO_PUBLIC_API_URL ?? fallback;
