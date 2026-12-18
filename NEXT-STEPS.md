# Next steps: an instructions tool for MOC designers

The plan for turning the build viewer into something designers pay for. It covers what to build,
in what order, and what to check first. It is not a marketplace: designers keep selling wherever
they already do, and this tool makes and protects their instructions.

## The product in one paragraph

A MOC designer uploads their model (a Studio `.io`, or an LDraw `.ldr` / `.mpd` file), tidies the
automatic steps in a step editor, and publishes interactive 3D instructions. Buyers purchase the
instructions wherever the designer sells (Gumroad, their own shop, and so on), get a licence key,
and use it to open the instructions on our site. The designer's model file is never handed to
buyers. Designers can also export build videos to promote their models. Designers pay us; buyers
pay the designer.

## Who it's for, and why they'd pay

**Designers who sell instructions** (on Rebrickable, Gumroad, Etsy, their own sites). Their problems:

1. **Making instructions is slow.** Laying out pages in Studio's Instruction Maker takes hours or days.
   We start them from automatic steps they only need to tidy.
2. **Piracy.** Selling the `.io` means it gets shared freely, and PDFs get forwarded. We keep the
   model on our server and show it only to buyers with a valid key.
3. **Marketing content.** Build videos, turntables and pull-apart clips for Instagram, TikTok,
   YouTube and listings are tedious to make by hand. We make them in one click.

Hobbyists viewing their own builds are a weak market (Studio is free and shows steps already).
They are welcome as free users, but they are not who we build for.

## What Studio doesn't do (where we focus)

BrickLink (owned by LEGO) makes Studio, and Studio already has an instruction maker, so we stay
away from competing on page layout and focus on what it doesn't do:

- Protected, per-buyer access to instructions, without handing over the file.
- Selling through any shop the designer already uses, with licence keys.
- Interactive 3D instructions on any device: turn, zoom, pull apart, tap a part to see what it is.
- One-click marketing videos.
- Fast instructions from automatic steps, for designers who don't want to lay out pages.
- Support for LDraw files too, so we aren't tied to Studio alone.

---

## How it works

### Designer flow
1. Sign up and upload a model file. It is stored privately (encrypted) under their account; only
   they can see or download it.
2. We convert it and split big steps automatically (this already works: `app/convert.py`).
   Parts we can't show are listed so they can fix them.
3. Tidy the steps in the step editor (Phase 3), add a title, cover image and notes.
4. Publish. They get a page like `oursite.com/build/manor`, locked to key holders.
5. Choose how buyers get keys (see "Buyer keys"), then list it for sale in their own shop.
6. Optional: export build videos for marketing.

### Buyer flow
1. Buys the instructions in the designer's shop. Payment goes to the designer; we are not involved.
2. The receipt contains a link to the instructions and a licence key made for that purchase.
3. Opens the link and enters the key once. We check the key, then unlock the instructions on
   their account or device.
4. Downloads the parts list as a BrickLink wanted list or Rebrickable list, orders the bricks.
5. Builds step by step in the viewer, on a laptop, tablet or phone.

### Buyer keys: how they're made and checked
Different shops, different methods. Support them in this order:

| Where the designer sells | How keys work |
|---|---|
| **Gumroad** | Gumroad makes a unique licence key per sale. We check it with Gumroad's licence-verify API, using the designer's product ID. Fully automatic. Do this first. |
| **Lemon Squeezy, Payhip** and similar | Also issue licence keys per sale with an API to check them. Add after Gumroad. Check each one's current API before building. |
| **Their own shop, Etsy, or anywhere else** | We generate a batch of single-use codes. The designer downloads them and hands one to each buyer (most shops can send a code from a list; otherwise by email). |
| **Rebrickable** | Unknown. Check whether Rebrickable lets designers send per-buyer codes or links before promising it. |
| **Free instructions** | A plain public link, no key. |

Each key unlocks one buyer (a few devices). A key that turns up being shared can be revoked.

### Piracy: what we can and can't promise
Be honest with designers here. Anything a buyer can see step by step can, with effort, be
rebuilt into a model file, as people already do from PDFs. The goal is to make copying annoying
and traceable, not impossible:

- The model file itself stays on our server, encrypted, and is never sent to buyers.
- The viewer gets the model one step at a time from our server, only for a valid key, never as
  one downloadable file.
- Each buyer's viewer shows their name or key (a watermark), so a leaked copy can be traced.
- Limits on how many devices a key works on; keys can be revoked.
- Keep the converted data in a form that isn't a ready-made model file.

That is already better than what designers have today (a forwardable PDF, or the `.io` itself).

---

## Build plan

Do these in order. Each phase is useful on its own.

### Phase 0: check demand (before building more)
- [x] Add **video export** to the viewer (Phase 1 below). It's small, and it's the demo.
- [ ] Make a 20-second clip of the Manor or clock tower building up and pulling apart.
- [ ] Message 10 designers who sell instructions on Rebrickable; post in Rebrickable's forums,
      Eurobricks, r/legomoc. Ask: would you use this, would you pay, and what would it need?
- [ ] Ask specifically: where do you sell, how do you deliver instructions now, how worried are
      you about piracy, how long do instructions take you?
- [ ] Decide whether to continue based on what designers say, not on what hobbyists say.

### Phase 1: marketing videos (free, the way in)
- [x] Make videos in the browser, frame by frame, as MP4 (the browser's video encoder plus the
      mp4-muxer library; older browsers fall back to recording in real time). Done: the video
      button in the viewer. A 15-second tall video of a 5,000-part model takes about 9 seconds.
- [x] Three styles: **build up** (steps playing in order, parts dropping in, the camera growing
      with the model), **spin** (finished model turning a full circle), **pull apart** (layers separating and closing).
- [x] Shapes: square (Instagram), tall (TikTok, Reels, Shorts), wide (YouTube, listings), in HD
      (1080) or 4K (2160). Lengths 15, 30, 60, 90 or 120 seconds. The camera keeps the model in
      the middle of every frame, going by what is actually on screen. 4K needs a browser with a 4K
      video encoder (Chrome, Edge, Safari on recent Macs).
- [x] Options: dark or light background, the model's title in the corner.
- [ ] **Follow** style (taken out for now): every step played as the viewer shows it with Follow
      new parts on. The code is still in the viewer; long videos are saved straight to a file.
- [ ] Later: any background colour, music, a "made with" mark that paid plans can remove
      (needs a product name first), a custom camera path, choosing which steps a video covers.
- Videos show the finished model, not where each part goes, so they give nothing away.

### Phase 2: more file formats
- [ ] Accept `.ldr` and `.mpd` uploads (LDraw: LDCad, LeoCAD, MLCad, Bricksmith). The converter
      already reads LDraw text, because that is what's inside a `.io`; this mostly means reading
      the file directly instead of unzipping it.
- [ ] Accept `.io` files from newer and older Studio versions (test several).
- [ ] For LEGO Digital Designer (`.lxf`) and Mecabricks: don't convert them ourselves; tell users
      to import into Studio and save as `.io`.
- [ ] On upload, list any parts we can't show, so the designer can swap them before publishing.

### Phase 3: the step editor (the core of the product)
Automatic steps go strictly bottom to top, which is a good start but not designer quality.
The editor is what makes it "instructions" rather than "a viewer".
- [ ] Merge, split and reorder steps.
- [ ] Move parts between steps (drag, or select parts in 3D and send them to a step).
- [ ] Mark a **sub-assembly**: a group of steps built separately and then attached. The viewer
      shows it built off to the side, then moving into place. (Studio submodels become
      sub-assemblies automatically.)
- [ ] A note per step (optional, short), and a suggested camera angle per step.
- [ ] Section headings (Base, Ground floor, Roof…).
- [ ] Save edits separately from the uploaded file. When the designer uploads a new version of
      the model, keep their edits wherever the parts still match (same part, colour, position).
- [ ] Preview exactly what buyers will see.

### Phase 4: hosting, accounts and storage
The current server (`app/server.py`) is a local prototype. For a hosted product:
- [ ] A proper backend with designer accounts (email sign-in), a database for models, steps,
      keys and buyers, and private file storage with encryption at rest.
- [ ] Each model: draft or published, its page address, its key method, its stats (keys used).
- [ ] Hosting with HTTPS, backups, and limits on upload size and conversion time.
- [ ] Privacy policy and terms (designers' files are their property; we only show them to their
      buyers).

### Phase 5: buyer access with keys
- [ ] Locked instruction pages: no key, no model.
- [ ] Gumroad key checking (first), then batch codes for any shop, then Lemon Squeezy / Payhip.
- [ ] Key limits (devices per key), revoking keys, a list of keys and when each was used.
- [ ] Step-by-step loading from the server for key holders (the viewer currently loads the whole
      model at once; change that for paid instructions).
- [ ] Buyer watermark in the viewer.
- [ ] Remember the buyer's place and parts checklist (the viewer does this already, per device).

### Phase 6: parts lists for buyers
- [ ] BrickLink wanted list (XML upload). The old design pipeline made these; the code is in
      git history (`tools/budget.py` before the web app commit).
- [ ] Rebrickable parts list (CSV).
- [ ] A printable parts list sorted by colour.

### Phase 7: charging designers
- [ ] Pick a pricing model after Phase 0 conversations. Options: monthly plans (by number of
      published models), a one-off fee per published model, or a small cut per key used.
      Video export free, with a "made with" mark removed on paid plans.
- [ ] Billing with Stripe.

---

## Things to sort out before a hosted launch

- **The part library.** The converter uses the parts library inside BrickLink Studio. That's fine
  on someone's own computer, but a hosted service can't redistribute Studio's files. Switch to the
  official **LDraw library** (free to use with credit, CC BY 4.0), plus its unofficial parts.
  Most of Studio's parts come from it; check how many Studio-only parts real models use.
- **Part names and BrickLink numbers.** These come from Studio's part table today. Replace with
  LDraw's own part names, plus Rebrickable's part data for BrickLink numbers (check Rebrickable's
  terms for that data).
- **Licence-key APIs.** Check Gumroad's (and the others') current licence APIs and terms before
  building on them.
- **Rebrickable's rules** for what designers may include with instructions sold there.
- **Platform risk.** BrickLink could add interactive or protected instructions to Studio, or change
  the `.io` format. Supporting LDraw files and focusing on selling, keys and videos keeps us
  useful even then.
- **The figure.** Character view's figure is built from library parts (head, cap, torso, arms,
  hands, hips, legs); rebuild it from the LDraw library when switching. Call it a figure or
  character in the app, not a "minifigure".
- **Trademarks.** Don't use "LEGO" or "BrickLink" in the product name or logo; saying the tool
  works with BrickLink Studio files is fine. Get proper advice before launch.

## What already exists (this repo)

- `app/convert.py`: `.io` → viewer data. Submodels built in place, big steps split automatically
  (any step over 15 parts, into steps of up to 10, lowest layer first).
- `app/server.py`: local upload server, cached conversions, demo models.
- `viewer/index.html`: 3D viewer with steps, pull-apart, part callouts, parts checklist,
  phone layout, and MP4 video export (build up, spin, pull apart; HD or 4K). Handles models of 5,000+ parts.
- Character view: a figure to scale stands on the build (the most open level spot, or the floor
  for models with no base); click it to fly into its eyes and walk around with the arrow keys.
  Walls block it, it steps up a plate and falls off edges. It could be a selling point for
  designers ("walk through my MOC"), and a way to show scale in videos later.
- `demos/`: the Starfighter and Twin-Boom Pulse, for showing people.
