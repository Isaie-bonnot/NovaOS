# NovaOS — Graphics and Windowing Architecture

**Status:** design draft v0.1. This document describes the intended graphics stack. It does not claim that a graphics driver, compositor, window manager, or desktop environment is implemented.

## 1. Goals

NovaOS should progress from reliable boot diagnostics to a graphical environment without coupling the kernel to a particular display device or desktop design.

The graphics stack should:
- support a simple early framebuffer console;
- separate display hardware from rendering and window management;
- keep privileged display operations behind narrow interfaces;
- define pixel formats, dimensions, stride, and buffer ownership explicitly;
- begin with a single-display, software-rendered path;
- leave room for accelerated graphics later.

The first platform is x86-64 under UEFI/QEMU. The system language is intended to be NOVA once its freestanding toolchain and ABI are ready.

## 2. Layered model

The proposed graphics stack contains:

1. **Firmware display handoff:** validated information about an available framebuffer, if supplied.
2. **Display driver:** owns the display resource and provides bounded presentation operations.
3. **Framebuffer/renderer interface:** defines pixel formats, surfaces, clipping, and drawing.
4. **Compositor:** combines visible surfaces into a final display image.
5. **Window manager:** tracks windows, focus, stacking, movement, and input routing.
6. **Desktop shell:** provides panels, launcher, settings, and user-facing navigation.
7. **Applications:** draw into surfaces through a documented graphics API.

Each layer should be independently testable. Applications must not write directly to hardware framebuffer memory.

## 3. Early boot console

The first visual milestone should be a simple console using a framebuffer provided through a validated boot handoff.

The framebuffer descriptor must include:
- base address or mapped resource identifier;
- width and height;
- pixel format;
- bytes per scanline;
- buffer size;
- ownership and lifetime rules.

Before use, validate that dimensions and stride do not overflow, the full memory range is valid, and the pixel format is supported. Never assume that width multiplied by bytes per pixel equals the actual scanline stride.

The console should initially support a small set of operations: clear, draw a glyph, draw a bounded rectangle, and print diagnostic text. It is not a full graphics driver.

## 4. Pixel formats and surfaces

A surface represents a two-dimensional pixel buffer with:
- width and height;
- pixel format;
- row stride;
- buffer length;
- ownership and access rights;
- lifecycle state.

The initial renderer may support one well-defined 32-bit pixel format. Other formats should be converted explicitly rather than guessed.

All drawing operations must clip to surface bounds and use overflow-safe coordinate calculations. A malformed or stale surface handle must be rejected.

## 5. Rendering model

The first implementation should use software rendering. A small renderer can provide:
- clear and fill rectangle;
- copy/blit between compatible surfaces;
- glyph and bitmap drawing;
- clipping;
- optional alpha blending after pixel semantics are defined.

Rendering must not read or write outside the target surface. The initial API should avoid complex shader, 3D, and GPU abstractions until a working 2D path exists.

## 6. Compositor

The compositor combines application surfaces into the display output.

Its responsibilities include:
- tracking visible surfaces;
- determining stacking order;
- clipping content to window bounds;
- combining surfaces in a defined order;
- tracking damaged regions to avoid unnecessary full-screen redraws;
- presenting a completed frame through the display interface.

The first compositor may redraw the entire screen for simplicity. Region-based redraw can be added after correctness is established.

The compositor must define how surface updates are synchronized so that applications cannot modify a buffer while it is being read without an explicit sharing rule.

## 7. Window manager

The window manager owns window-level policy, not hardware access.

Initial responsibilities:
- create and destroy windows;
- maintain position and dimensions;
- maintain stacking order;
- track the focused window;
- route keyboard and pointer events;
- enforce per-process ownership;
- constrain window geometry to the display area.

The first version can support fixed-size or simply resizable rectangular windows. Decorations, animations, virtual desktops, and advanced tiling are later features.

## 8. Input integration

The graphics environment consumes normalized events from the input subsystem. It must not depend directly on a PS/2, USB, or other controller driver.

The window manager decides which window receives pointer and keyboard events. Focus changes and event delivery must respect process permissions and window ownership.

Input queues must be bounded and define behavior when full. A slow or unresponsive application must not block the entire input path.

## 9. User-space API and isolation

Applications should receive handles to their own surfaces and windows, not raw pointers to display hardware.

The kernel or a privileged graphics service must validate:
- surface dimensions and allocation size;
- pixel format and stride;
- ownership and access rights;
- drawing request bounds;
- surface lifetime and concurrent access.

The eventual user-space API should separate drawing commands from window-management policy. The exact API and transport remain open decisions.

## 10. Display drivers and acceleration

A display driver exposes a generic presentation interface. It owns hardware-specific mappings and mode information.

Initial support should use a firmware-provided framebuffer where available. This is sufficient for early diagnostics and a basic software-rendered desktop prototype, but it does not imply support for changing display modes or GPU acceleration.

GPU acceleration requires a separate design covering command submission, memory management, synchronization, reset handling, and isolation. It is explicitly outside the first graphics milestone.

## 11. Performance and reliability

- Bound all surface dimensions and allocations.
- Use checked arithmetic for stride and buffer-size calculations.
- Avoid unbounded work in interrupt context.
- Define frame and event scheduling behavior.
- Ensure destroyed windows invalidate associated handles.
- Handle display loss or invalid framebuffer metadata without corrupting kernel state.
- Keep a text diagnostic path available when graphics initialization fails.

## 12. Testing strategy

1. Host-side tests for pixel-format conversion and clipping.
2. Tests for stride, size, and overflow validation.
3. Surface allocation and lifetime tests.
4. Renderer tests against small in-memory buffers with known expected pixels.
5. Compositor tests for stacking, clipping, and damaged regions.
6. QEMU tests for framebuffer handoff and early console output.
7. User-space tests for window ownership and input routing.

Tests should include zero-sized surfaces, extreme dimensions, invalid strides, out-of-bounds rectangles, stale handles, and allocation failures.

## 13. Implementation order

1. Define the framebuffer handoff descriptor and validate it.
2. Implement a bounded early text console.
3. Define pixel formats and in-memory surface objects.
4. Implement fill, copy, clipping, and glyph drawing.
5. Present a single software-rendered surface.
6. Add a compositor with simple stacking.
7. Add normalized input integration.
8. Add a basic window manager.
9. Add a small desktop shell and application surface API.
10. Consider acceleration only after the software path is stable.

## 14. NOVA implementation requirements

Before graphics code is implemented in NOVA, the toolchain must support:
- freestanding compilation and a documented ABI;
- fixed-width integers and predictable data layout;
- explicit memory and buffer ownership;
- safe access to mapped device resources;
- synchronization primitives;
- host-testable modules for rendering logic.

No NOVA syntax or compiler feature is assumed here. This document is a design specification, not an implementation.

## 15. Open decisions

- Exact framebuffer handoff structure and mapping policy.
- Initial pixel format.
- Font format and glyph source.
- Maximum surface dimensions and memory budget.
- Whether the compositor runs in kernel space or as a privileged service.
- Window-manager and application API boundary.
- Event queue limits and scheduling policy.
- Future GPU support strategy.

## 16. Completion criteria

The graphics stack is implemented only when:
- framebuffer metadata is validated before use;
- the early console renders correctly in the emulator;
- software rendering passes bounds and pixel tests;
- a compositor presents multiple surfaces correctly;
- input events are routed to the correct focused window;
- application handles cannot access another process's surfaces without authorization.
