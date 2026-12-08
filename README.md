# Super Dad's Cookbook

The recipe website at superdadscookbook.com, built with [Astro](https://astro.build) and hosted on Netlify. Every time a change is saved to this GitHub repository, Netlify rebuilds the site and puts the new version live within a minute or two.

## Add a new recipe

1. Open the `src/content/recipes/` folder.
2. Copy one of the existing recipe files and give it a new name. Use lowercase words joined by dashes, like `grilled-cheese.md`. The file name becomes the web address: `superdadscookbook.com/recipes/grilled-cheese/`.
3. Change the details at the top of the file, between the two `---` lines:

| Field | What to put |
| --- | --- |
| `title` | Recipe name |
| `description` | One or two sentences shown on recipe cards and in Google |
| `category` | One of: Breakfast, Lunch, Dinner, Sides, Breads, Snacks, Dessert, Drinks, Basics (Basics = mixes, sauces and seasonings) |
| `prepMinutes` / `cookMinutes` | Numbers only, like `15` |
| `restMinutes` / `restLabel` | Optional waiting time, like `720` and `Rise` for an overnight rise. It's added to the total time |
| `adaptedFrom` | Not used (Dec 7, 2026: recipes carry no outside credit). The site still supports it: `{ name, url }` shows an "Adapted from" link |
| `servings` | Shown after "Makes", like `4 servings` or `12 muffins` |
| `date` | The day you added it, like `2026-11-06` |
| `tags` | Optional words in brackets, like `[kid-friendly, weeknight]` |
| `ingredients` | One line per ingredient, each starting with `- ` |
| `steps` | One line per step, each starting with `- `, in order |
| `tips` | Optional extra tips, same format |
| `featured` | Optional. `true` puts it in the "Try this one tonight" box on the home page |
| `draft` | Optional. `true` hides it from the live site |

If a line contains a colon (`:`), wrap the whole line in double quotes.

To split ingredients into sections, use this format:

```yaml
ingredients:
  - section: For the cake
    items:
      - 2 cups flour
      - 1 cup sugar
  - section: For the frosting
    items:
      - 1 cup powdered sugar
```

Anything you write below the second `---` line shows up above the ingredients, which is a good place for a short story about the recipe.

## Add a photo

Put the photo in the `public/images/` folder (create it the first time), then add these two lines to the recipe:

```yaml
image: /images/grilled-cheese.jpg
imageAlt: Golden grilled cheese sandwich cut in half
```

Any phone photo works, portrait or landscape. Before each build, `scripts/photos.mjs` cuts every photo in `public/images/` into the sizes the site uses (cards, the recipe banner, the home page and Google's square, 4:3 and 16:9 images), cropping from the middle of the picture. If a crop cuts off the food, set where to crop that photo from in `PHOTO_FOCUS` in `src/lib/photo-sizes.mjs`. The sized copies go in `public/images/sized/` and aren't saved in git. The copies drop the phone's hidden data (like location), but the original file is public too, so strip it from the original before adding it. Google needs a photo before it will show a recipe with a picture in search results.

If a page starts showing photos at a new size, add that size to `src/lib/photo-sizes.mjs`. The build stops with a message if a size is missing.

Recipes without one of your own photos use a free Unsplash photo as a stand-in: put the full Unsplash address in `image`. Since Dec 7, 2026 the site shows no photo credits. (The site still supports `photoCredit` and `photoCreditUrl` for a credit line under the photo, but no recipe uses them.)

## Cookbook studio look for your photos

Every photo you send gets the same "cookbook studio" treatment before it goes on the site:

```
python3 scripts/studio-look.py <photo from your phone> public/images/<name>.jpg [--trim 5]
```

It turns the photo upright, leaves out the phone's hidden data (time, camera, location), balances the colors off the neutral things in the shot and warms them a touch, brightens it, opens up the shadows, lifts dull colors without making carrots neon, sharpens a little and softly darkens the edges. `--trim 5` cuts 5% off each edge when the counter shows around a pan. All the settings are at the top of the script, so changing one changes the look for every photo from then on.

## Recipe wording

Each recipe is its ingredients and plain steps in our own words, with no outside credit. Don't copy anyone's description, story or tips; write the description and any tips fresh.

## Link one recipe to another

When a recipe is made with another recipe on the site (a dough, a sauce, a spice mix), add a
`uses` line so readers can jump between them:

```yaml
uses:
  - recipe: simple-burger-buns   # the other recipe's file name, without .md
    note: Make the dough through its 1-hour rise.   # optional
```

The recipe shows a "Make first" box at the top of its ingredients, and the other recipe shows
"Use it to make" with a link back, automatically. The build stops with a clear message if the
file name is wrong or that recipe is still a draft.

## Batch-size buttons

Every recipe page has ½×, 1×, 2×, 3× and 4× buttons above the ingredients. They multiply the
amounts in the ingredient list and the "Makes" line, and switch to easier kitchen measures where
it helps (4 tablespoons becomes ¼ cup, ⅞ cup becomes ¾ cup plus 2 tablespoons). Amounts in the
steps stay at 1×, and the page says so. Nothing in the recipe files needs to change: write
ingredients the usual way, starting with the amount ("1½ cups milk", "2 large eggs").

The scaling rules live in `src/lib/scale-amounts.mjs`. After changing them, run
`node scripts/test-scale.mjs` (add `--all` to print every recipe at 2× and ½×).

## The look: logo, colors and fonts

The site uses the "Comic Hero" look: thick dark outlines, hard drop shadows and halftone dots.

- **Logo:** a flying spatula wearing a red cape, on a yellow badge. It is drawn in
  `src/components/Emblem.astro` (a big version for the home page, a simple one for the header and footer).
- **Colors** (set at the top of `src/styles/global.css`): Hero Blue `#1E3FBF`, Cape Red `#E43A2F`,
  Power Yellow `#FFC928`, Night Ink `#141833`, Sky `#EAF0FF`.
- **Fonts:** Bangers for the logo and titles, Atkinson Hyperlegible Next for everything else.
- **Browser-tab and phone icons:** made from the logo by `node scripts/icons.mjs`, which writes
  `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192.png` and `icon-512.png` into `public/`.
  Run it again only if the logo changes.
- **Share picture** (`public/og-image.png`, 1200×630): shown when someone shares the home page or
  another page without its own photo. Recipe pages use the recipe photo instead.

## Work on the site on your own computer (optional)

You need [Node.js](https://nodejs.org) version 22 or newer.

```sh
npm install
npm run dev      # preview at http://localhost:4321
npm run build    # build the finished site into the dist/ folder
```

## Hosting

- Netlify builds the site with `npm run build` and publishes the `dist/` folder (see `netlify.toml`).
- `superdadcookbook.com` (without the "s") redirects to `superdadscookbook.com`.
- HTTPS certificates are issued and renewed by Netlify automatically.
