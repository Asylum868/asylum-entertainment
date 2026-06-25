# Asylum Entertainment website

This is a static website that can be hosted inexpensively on Netlify or another static hosting provider.

## Add photographs from your computer

1. Double-click `Start Site Manager.command` on a Mac, or open a terminal in this folder and run `python3 tools/site_manager.py`.
2. The Site Manager opens in your browser.
3. Choose a photograph, add its title, category, and description, then select **Resize and add photo**.
4. Use **Preview website** to check your changes.
5. Select **Prepare upload folder** when you are finished.

Your publishable website is placed in the `ready-to-upload` folder. Drag that folder into your hosting provider when you want to publish an update.

## Before the first launch

- Replace the demo photographs with your own work in the Site Manager.
- Confirm the package names and prices in `services.html`.
- Confirm that `bookings@asylumentertainment.com` is the correct email address.
- On Netlify, enable form detection and add an email notification for the `booking` form.

## Publish on Netlify

1. Create or sign in to a Netlify account.
2. Open Netlify Drop.
3. Drag the `ready-to-upload` folder onto the upload area.
4. In the new site's **Forms** area, enable form detection.
5. Under form submission notifications, add the email address that should receive booking requests.
6. Add a custom domain from the site's domain settings if you own one.
