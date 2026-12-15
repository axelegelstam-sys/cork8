CORK8 STUDIO — Build 01
Original independent starter project. No original Cork7 code or assets used.

This is a Vite/React/Three.js source project, NOT a static site that runs by opening index.html directly. It includes a real skinned GLB model, 16-joint skeleton, nine animation clips (Ride, Crouch, Air, Land, Mute, Tail, Japan, Safety, Nose). Model is original procedural geometry, not a professional Blender-sculpted character. Grabs are approximate poses, not inverse-kinematics hand-to-ski constraints. Ski physics, park and scoring are prototypes; rails are scenery only. No multiplayer, account system, sound, replay or actual outfit customization yet. Ground shadows are off.

CHROMEBOOK: Use an allowed GitHub and Vercel account. Create a new GitHub repository. Upload the files in this archive directly into its root (not the ZIP). In Vercel, import the repository, select Vite if not detected, build command npm run build, output directory dist. Deploy. The dependencies are bundled by Vite, so gameplay does not fetch Three.js from a CDN. WebGL2 is required; if a managed device blocks WebGL, use an approved compatible device rather than changing restrictions.

PC LOCAL: install Node.js 20.19+ or 22.12+, then npm install, npm run dev; open the URL printed in the terminal. npm run build produces dist. GitHub Pages requires a build workflow or upload of built dist, not direct source publishing.

BLENDER: File > Import > glTF 2.0 > rider.glb. Model contains a skeleton and animation clips. Edit and re-export the same filename, preserving clip names, facing -Z, scale in metres, origin at feet. A new artist-made mesh and custom animations can replace this asset. build_rider.py regenerates the original model (numpy and scipy required). The game loads the GLB with GLTFLoader and drives it with AnimationMixer.

Controls: W/S accelerate/brake, A/D turn, hold/release SPACE to jump, Q/E spin, R flip, F cork, V bio, B flatspin, 1–5 grabs, T reset, Esc pause. Settings change bindings, FOV, quality, FPS limit and camera distance.

TEST STATUS: JavaScript engine syntax checked and GLB binary structure validated. React build and runtime could not be tested because package downloads are unavailable in the authoring environment. No claim of working deployment or parity with Cork7 is made.
