# PancakeSlicer for umbrelOS

A community app store for [umbrelOS](https://umbrel.com) with one app: [PancakeSlicer](https://github.com/ZimengXiong/PancakeSlicer), a 3D printing slicer with a web interface. It installs, opens and updates like any other Umbrel app. No Portainer or Dockge needed.

![PancakeSlicer](gallery/1.png)

## Install

1. In umbrelOS, open the **App Store**.
2. Open the **⋯** menu at the top right and choose **Community App Stores**.
3. Paste `https://github.com/zippy-duppy24/umbrel-pancakeslicer` and add it.
4. Open the **Pancake** app store and install **PancakeSlicer**.

The app opens at `http://umbrel.local:6869`, behind your Umbrel login.

### Deutsch

App Store öffnen → **⋯** oben rechts → **Community App Stores** → `https://github.com/zippy-duppy24/umbrel-pancakeslicer` einfügen und hinzufügen → **PancakeSlicer** installieren.

## Good to know

- **Printers:** automatic discovery may not work from inside the container. Add the printer with its IP address instead. Only private network addresses are allowed by default (`ORCA_WEB_PRINTER_NETWORK`).
- **Data:** projects, profiles and printers are stored in the app's data folder and survive restarts and updates. Uninstalling the app deletes them.
- **Memory:** the container may use up to 8 GB of RAM, the upstream default.

## Update to a new PancakeSlicer version

1. In `pancake-slicer/docker-compose.yml`, change the image tag and digest. Get the digest with `docker buildx imagetools inspect zimengxiong/pancakeslicer:<version>`.
2. In `pancake-slicer/umbrel-app.yml`, change `version` and fill in `releaseNotes`.
3. Push. umbrelOS then offers the update.

## Credits

PancakeSlicer is developed by Zimeng Xiong and contributors and licensed under AGPL-3.0. This is an unofficial package. Report problems with the slicer [upstream](https://github.com/ZimengXiong/PancakeSlicer/issues), and problems with the Umbrel package in this repository.
