# Desktop Environment Design

**Status:** design draft only — no desktop implementation exists yet.  
**Scope:** the graphical user environment that runs above the NovaOS kernel and user-space services.

## 1. Goals

The NovaOS desktop should provide a coherent, responsive environment for everyday use while keeping the core system small and understandable.

Primary goals:
- Start only after the kernel, essential drivers, storage, graphics, input, and session services are ready.
- Keep the desktop shell separate from privileged system services.
- Support keyboard-first navigation as well as pointer and touch input where hardware permits.
- Make failures recoverable: a crashed panel should not require a kernel restart.
- Expose system capabilities through documented NOVA APIs rather than private shortcuts.

Non-goals for the first graphical milestone:
- 3D effects, complex compositing, multiple desktop shells, and advanced themes.
- A full accessibility framework on day one, although the architecture must not block one.
- Running desktop applications with kernel privileges.

## 2. Layering

The desktop is a user-space composition of distinct processes or services:

1. **Display service:** owns display discovery, modes, framebuffer or graphics-device access, and display configuration.
2. **Input service:** normalizes keyboard, pointer, and touch events.
3. **Compositor:** combines application surfaces and controls visibility, stacking, clipping, and presentation.
4. **Window manager:** applies window placement, focus, decorations, and workspace policy.
5. **Desktop shell:** panel, launcher, notifications, status indicators, and desktop-level actions.
6. **Applications:** file manager, settings, terminal, and third-party programs.

The exact process split is an implementation decision. The security boundary is not: applications must not directly control privileged display hardware.

## 3. Startup sequence

The intended startup order is:

1. Kernel initializes memory management, scheduling, interrupts, and the device model.
2. Essential storage and graphics drivers become available.
3. System services start and publish their readiness state.
4. The login/session service authenticates a user and creates a session.
5. The compositor connects to the display service and creates the first output.
6. The window manager starts and registers its policy.
7. The shell starts and loads user-level preferences.
8. Session applications are launched according to explicit user settings.

Each step must have a timeout and a diagnosable failure state. If the graphical session fails, the system should preserve a text-based recovery path where supported.

## 4. Shell components

### Panel

The initial panel may contain:
- Application launcher.
- Task switcher or open-window list.
- Workspace indicator.
- Clock and date.
- Network, audio, and power status.
- Notification indicator.

Status indicators must display service-reported state; they must not infer that a device is working merely because it was detected.

### Launcher

The launcher lists installed applications using package metadata and per-user visibility settings. It should support keyboard search, categories, pinned items, and clear indication when an application is unavailable.

Launching an application goes through the session/application service. The shell must not construct arbitrary privileged command lines.

### Notifications

Notifications are submitted through a user-space notification API. They include an application identity, urgency, summary, optional body, and permitted actions. The service must:
- Validate the sender's identity and message size.
- Rate-limit noisy senders.
- Respect per-application user preferences.
- Avoid exposing private notification content on a locked session.
- Treat notification actions as requests that require normal authorization.

### Desktop and workspaces

The first version can provide a simple background and one workspace. The interfaces should allow multiple workspaces later without changing the application surface protocol.

## 5. Window management

The window manager is responsible for:
- Focus and input routing.
- Stacking order and activation.
- Move, resize, minimize, maximize, and close requests.
- Workspaces and output assignment.
- Window decorations and basic tiling policy.

Applications request state changes; the window manager decides whether to honor them. An application must not be able to steal focus repeatedly or draw over protected system UI.

The initial policy should favor predictable behavior over extensive customization.

## 6. Core applications

### File manager

The file manager uses the VFS and user-session APIs. It must not bypass file permissions. It should show permission failures clearly and avoid silently retrying an operation with elevated rights.

### Settings

Settings should use service APIs for display, input, sound, network, appearance, and user preferences. Each setting page should report whether a change is applied immediately, requires a service restart, or requires a new session.

### Terminal

A terminal is an ordinary user application connected to a pseudo-terminal service. It is not a privileged system console by default. Recovery consoles are separate and governed by system policy.

## 7. Input, display, and accessibility

- Normalize input events before delivery to applications.
- Support focus traversal and keyboard shortcuts.
- Make pointer operations optional for core navigation.
- Use logical coordinates and explicit scale factors.
- Handle display mode changes as transactions with a safe fallback.
- Provide high-contrast and scalable text settings when the font/rendering stack supports them.
- Expose accessible names, roles, and state through a stable accessibility interface.
- Do not assume a particular screen size, pixel density, keyboard layout, or pointing device.

Accessibility support is an architectural requirement, even if the initial implementation is limited.

## 8. Service interactions

The desktop depends on:
- Session manager for login, logout, lock, and user identity.
- Compositor and display service for surfaces and outputs.
- Input service for normalized events.
- VFS for file access.
- Audio service for volume and output selection.
- Network service for connectivity state.
- Package manager for application catalogue data.
- Notification service for user-visible events.
- Power service for suspend and shutdown requests.

Service unavailability must produce a visible, actionable state rather than a shell crash.

## 9. Security boundaries

- The shell runs with the logged-in user's identity.
- Applications receive only the handles and capabilities they need.
- Hardware access remains behind drivers and system services.
- A window title, icon, notification, or package description is untrusted display data.
- The compositor must validate surface dimensions, formats, and buffer ownership.
- Lock-screen content must not leak private notifications or application previews.
- Administrative actions use an explicit authorization service; the shell itself is not a privilege escalation mechanism.

## 10. NOVA implementation requirements

NOVA is the intended primary language for NovaOS system software and desktop components. This document does not invent NOVA syntax.

Before desktop components can be implemented in NOVA, the language toolchain must demonstrate:
- Native target compilation and linking for the chosen NovaOS ABI.
- A stable application entry point and executable format.
- System-call and IPC bindings.
- Memory-safe handling patterns or clearly specified unsafe boundaries for graphics buffers and shared memory.
- A usable standard library subset for strings, collections, errors, and event loops.
- Debug symbols and diagnostic output.

Until those capabilities exist, desktop work remains specification and interface design; no placeholder NOVA source should be presented as working code.

## 11. Testing strategy

- Unit tests for focus policy, window state transitions, and notification validation.
- Protocol tests for surface creation, resizing, and buffer lifetime.
- Integration tests for session startup and orderly logout.
- Fault-injection tests for compositor, display, and notification service restarts.
- Permission tests proving applications cannot read another user's files or access device handles without authorization.
- Accessibility tests for keyboard-only navigation, focus visibility, and accessible metadata.
- Screenshot-based regression tests once a deterministic renderer exists.

## 12. Staged implementation

1. Define the surface, input-event, and window-management protocols.
2. Implement a minimal display service and software compositor.
3. Implement a basic window manager with one workspace.
4. Add a minimal shell with launcher, panel, and status indicators.
5. Add session integration, lock, and logout.
6. Add file manager and settings applications.
7. Expand accessibility, workspaces, notifications, and multi-output support.

## 13. Open decisions

- Which graphics API and surface format should be the initial stable ABI?
- Should the first compositor be a separate process or part of a minimal display service?
- Which input devices are required for the first supported hardware profile?
- What is the minimum font and text-rendering stack?
- Which accessibility protocol should be adopted as the first stable interface?

These decisions should be recorded in the architecture decision log before implementation begins.
