# Personal site

The site rebuilds itself about a minute after every change on the `main` branch.

## Add a PDF

1. Open the `files` folder, then a subject folder such as `Quantum mechanics`.
2. Choose **Add file → Upload files**, drop your PDFs and press **Commit changes**.

- The folder name is the subject, and each subject gets its own shelf on the Files tab. Empty folders don't show. To make a new subject, choose **Add file → Create new file** and type `files/General relativity/.gitkeep`.
- The home page shows the six newest finished files. To keep an unfinished file off it, put it in a folder called `In progress` inside the subject: `files/Quantum mechanics/In progress/notes.pdf`. It still appears on the Files tab, marked "In progress".
- The file name is the title: `Quantum_strings.pdf` shows as "Quantum strings".
- The date is the day you added the file. To set another, start the name with it: `2026-10-03 Quantum strings.pdf`.
- For a description, add a text file with the same name and `.note.txt`: `Quantum_strings.note.txt`.
- The GitHub website accepts files up to 25 MB each; `git push` accepts up to 100 MB.

## Write a post

Start one in a topic: [Physics](https://github.com/Saunset/saunset.github.io/new/main/posts/Physics?filename=my-post.md&value=%23%20Title%20of%20the%20post%0A%0AWrite%20here.%0A%0A%21%5BCaption%20of%20the%20photo%5D%28photo.jpg%29%0A), [University](https://github.com/Saunset/saunset.github.io/new/main/posts/University?filename=my-post.md&value=%23%20Title%20of%20the%20post%0A%0AWrite%20here.%0A%0A%21%5BCaption%20of%20the%20photo%5D%28photo.jpg%29%0A) or [Personal](https://github.com/Saunset/saunset.github.io/new/main/posts/Personal?filename=my-post.md&value=%23%20Title%20of%20the%20post%0A%0AWrite%20here.%0A%0A%21%5BCaption%20of%20the%20photo%5D%28photo.jpg%29%0A). Change `my-post.md` to a name of your own, write, and press **Commit changes**.

- The folder inside `posts` is the topic, and the Blog tab has a button for each. A new folder makes a new topic.
- The first line, `# Title`, is the title. The date is the day you add the post, unless the name starts with one: `2026-12-29-my-post.md`.
- Math goes between `$...$`, or `$$...$$` for its own line.
- Link one of your files with `[my notes](files/Quantum%20mechanics/notes.pdf)`. In links, write spaces as `%20`.
- The home page shows the three newest posts. A post in a folder called `In progress` is left out of the site, but anyone can still read it in this repository.

## Add photos to a post

1. Open the topic's folder in `posts`, choose **Add file → Upload files** and upload the photo there. Do this before you write the post.
2. In the post, write `![Caption](photo.jpg)` on its own line, with the exact name of the photo.

- The first photo is also the post's picture in the list. Several photos on lines next to each other become a gallery.
- JPG, PNG, WebP and iPhone HEIC all work.
- The site's copy of a photo is made smaller, and its hidden data, such as where it was taken, is removed. **The original you upload here keeps that data and is public**, so turn off location before you upload. Videos aren't cleaned at all.

## Change the picture at the top

Upload a wide photo named `banner.jpg` to the main folder of this repository, over the old one. Any colours work: the site turns it grey and darkens it so the text and the hydrogen atom stay readable. The top and bottom are trimmed on wide screens, and the sides are cut off on phones. Then change `banner_credit` in `profile.json` to match the new photo, or set it to `null` if the photo is yours. The current photo's licence requires its credit.

## Change your name, intro or links

Edit `profile.json`. `about` is the text over the picture and `tagline` is the line under your name. Links can start with `https://` or `mailto:`.

## Contact form

Messages go through [Web3Forms](https://web3forms.com), which emails them to you. Get a free access key there with the address that should receive the messages, and paste it as `contact_key` in `profile.json`. The key is made to be public and doesn't show your address. Without a key, the contact section is hidden. **Never write your email address in this repository**, because everything here is public.

## Things to know

- Everything here is public, including older versions of files you delete. Don't upload anything private, or book scans you have no right to share.
- To preview on your computer: `python3 build.py`, then `python3 -m http.server -d _site`. This needs `poppler-utils`, `pillow` and `pillow-heif`.
- `vendor` holds pdf.js, KaTeX, marked and DOMPurify, each with its license.
