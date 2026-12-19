# Jarvis Mobile — Android background agent

This is the native Android foundation for a user-started Jarvis background agent.

## Build
Open this folder in Android Studio and sync Gradle. Build/install the debug APK from Android Studio or run `./gradlew assembleDebug` on a machine with Android SDK and Gradle configured.

## Current behavior
- Native Android app with Start/Pause controls.
- Starts a foreground service with a persistent notification.
- Requests notification permission on Android 13+.
- Uses sticky service restart and attempts restart after device boot.
- Background service scaffold only; it does not yet connect to GPT/Claude, continuously listen to the microphone, or run the full Jarvis agent loop.

## Reality of “100% always on”
Android and device manufacturers can still kill or restrict services due to battery management, user force-stop, permission changes, reboot state, thermal conditions, and OS policy. Foreground service plus battery-optimization exemption (user-granted in system settings) is the most robust normal route, not a guarantee of 100% uptime. Continuous microphone listening requires a clearly disclosed microphone foreground service, permission, notification, and additional OS constraints; this scaffold deliberately does not secretly or continuously record audio.

## Next integration
Connect this service to the existing OpenJarvis API/agent runtime using authenticated HTTPS, a retry/backoff worker, local encrypted settings, and explicit user controls for voice, network actions, and automation. Never embed provider API keys in the APK.
