# Pebble Trouble • Draft 10 • Edit 2

[Watch the review copy](Pebble-Trouble-D10-edit2-preview.mp4) • [Subtitles](Pebble-Trouble-D10-edit2.srt) • [Staging notes and build instructions](README-edit2.md)

The preview is a smaller 720p encode with mono sound. To recover the original review movie and source ZIP after pulling the repository, run these commands from this folder in macOS or Linux.

    cat originals/Pebble-Trouble-D10-edit2.mp4.part* > Pebble-Trouble-D10-edit2.mp4
    cat originals/Pebble-Trouble-D10-edit2-source.zip.part* > Pebble-Trouble-D10-edit2-source.zip
    shasum -a 256 -c SHA256SUMS

Extract the ZIP into a separate working directory before rebuilding. Both movies use the same subtitle timing.
