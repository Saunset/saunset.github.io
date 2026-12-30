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

Create `posts/2026-12-29-particle-in-a-box.md`:

    # Particle in a box

    Inline math $E_n$ and display math:

    $$E_n = \frac{n^2\pi^2\hbar^2}{2mL^2}$$

    Link a file: [my notes](files/Quantum%20mechanics/Quantum_strings.pdf)

Put images in `posts` and show them with `![A plot](posts/plot.png)`. In links, write spaces as `%20`.

The home page shows the three newest posts. A post in `posts/In progress` is left out of the site, but anyone can still read it in this repository.

## Change your name, intro or links

Edit `profile.json`. Links can start with `https://` or `mailto:`.

## Things to know

- Everything here is public, including older versions of files you delete. Don't upload anything private, or book scans you have no right to share.
- To preview on your computer: `python3 build.py`, then `python3 -m http.server -d _site`. This needs `poppler-utils`.
- `vendor` holds pdf.js, KaTeX, marked and DOMPurify, each with its license.
