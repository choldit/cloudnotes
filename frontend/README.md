# CloudNotes Frontend

This folder contains a standalone single-page frontend for the meeting recorder flow.

## What it does

- Lets a user register or log in against the Django API.
- Lets the user upload a recorded audio file.
- Keeps recordings private per user on the backend.
- Shows a recordings list, transcript placeholder, summary, and takeaways section.

## How to use

Open `index.html` in a browser. The demo seeds one sample account:

- Email: `jordan@cloudnotes.app`
- Password: `demo1234`

This frontend is already wired to the Django API at `http://127.0.0.1:8000/api`.