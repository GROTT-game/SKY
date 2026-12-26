# SKY Android Companion

The Android companion is planned as an installable, mobile-first companion to the Windows host.

## Current status

The shared responsive dashboard is the first UI foundation. Secure phone-to-PC pairing is **not implemented yet**. The PC server currently binds to localhost only, so it cannot be reached from a phone.

## Planned pairing requirements

- Explicit pairing initiated by the PC owner.
- A one-time pairing code and authenticated local connection.
- Clear connected-device list and a revoke button.
- No open unauthenticated LAN API.
- Camera, microphone, and room-awareness permissions remain off unless the user explicitly enables a feature.

A later milestone will add the secure pairing flow before enabling network access.
