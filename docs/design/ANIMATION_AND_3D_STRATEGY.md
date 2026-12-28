# Animation, Motion & 3D Strategy — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)
> Hardware Constraint: **Intel Core i5 12th Gen, 16 GB RAM, Intel Integrated Graphics**

## 1. Library Research & Selection Summary

| Category | Evaluated Libraries | Final Selection | Why Selected (and Why Others Were Excluded) |
| :--- | :--- | :--- | :--- |
| **UI Animation & Motion** | Motion (`motion/react`), GSAP (now 100% free via Webflow), AutoAnimate, React Spring, CSS Transitions | **Motion (`motion/react`)** + **CSS Transitions** | Declarative React state transitions (`AnimatePresence`, `layoutId`, spring physics) fit stateful agent dashboards naturally. GSAP is kept *optional* (not bundled in MVP) since we are building an interactive app, not a scroll-marketing site. |
| **3D / WebGL** | Three.js, React Three Fiber (R3F) + Drei, Spline, CSS 3D | **React Three Fiber + Three.js + Drei** *(selective hero only)* | R3F gives full tree-shaking, `InstancedMesh`, and manual `dpr` clamping for integrated GPUs. Spline was rejected because its generalized runtime and heavy shadows easily stutter on Intel integrated graphics. |
| **Workflow Graphs** | `@xyflow/react` (React Flow), ELK.js, Dagre, Cytoscape.js, D3.js, Mermaid | **`@xyflow/react` + ELK.js** | React Flow renders rich interactive React cards inside nodes; ELK.js handles nested subflows and parallel lanes (Dagre is unmaintained/weak on subflows; D3-force jitters during interaction). |
| **Smooth Scrolling & Polish** | Lenis, GSAP ScrollTrigger, Magic UI (MIT), Aceternity UI | **Native CSS Scroll** + **MIT Magic UI patterns** | Lenis was intentionally excluded inside dashboard panes because virtualized log terminals and code viewers work best with native scroll. Avoided paid Pro component lock-in. |

---

## 2. Selective 3D Strategy (Zero Bloat, High Impact)

**Rule**: Use WebGL 3D **only** where it genuinely elevates spatial understanding—specifically the **Central Orchestration Neural Hub** on the Main Dashboard hero (an interactive low-poly 3D node-ring showing the central Orchestrator connected to the 5 specialized roles, lighting up dynamically as SSE events arrive).

### Mandatory Performance Guardrails for Integrated Graphics
1. **Dynamic Import (`ssr: false`)**: Load R3F/Three.js via `next/dynamic` so initial page hydration stays fast and server builds never touch `window`.
2. **DPR Clamping**: Always set `<Canvas dpr={[1, 1.5]} frameloop="demand" | adaptive>` so HiDPI screens never push 4K WebGL framebuffers through integrated graphics.
3. **Low Draw-Call Budget**: Use `InstancedMesh` and lightweight `MeshStandardMaterial` / `MeshBasicMaterial`; zero heavy real-time shadow maps or multi-pass bloom post-processing.
4. **Visibility Pause**: Pause animation loop automatically when scrolled out of viewport (`IntersectionObserver`) or when browser tab is hidden.
5. **Accessible Fallback**: If `prefers-reduced-motion: reduce` or the user toggles *Low-Power Mode* in System Settings, render a crisp static SVG/CSS constellation instead of mounting WebGL.

---

## 3. Motion Choreography Rules

- **Functional, Never Distracting**: Every animation communicates state (e.g., animated dashed React Flow edge = active handoff; subtle cyan pulse = LLM streaming; smooth height transition = expanding a stack trace).
- **Duration Caps**: Micro-interactions `120–180ms`, panel/card entrances `220–300ms`, zero blocking splash screens.
- **Global Reduced Motion**: Wrap the app root in `<MotionConfig reducedMotion="user">` so all Motion transitions degrade gracefully to instant opacity fades.
