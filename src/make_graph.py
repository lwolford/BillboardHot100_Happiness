import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import matplotlib.image as mpimg
import matplotlib.colors as mcolors
import matplotlib.patches as patches
import matplotlib.offsetbox as offsetbox
import numpy as np
import os
from PIL import Image
from matplotlib.lines import Line2D
from matplotlib.patheffects import withStroke

spotify_green = '#1DB954'
spotify_red = '#B91D34'
spotify_purple = '#A21DB9'
spotify_song_card = '#2B2B2B'
# 2026 update: absolute path after moving scripts into src/.
custom_font = FontProperties(fname=r'C:\Users\13012\PycharmProjects\BillboardHot100\CircularStd-Black.otf')


def create_circle_mask(img):
    image_shape = img.shape[:2]
    radius = min(image_shape) // 2
    center = (image_shape[0] // 2, image_shape[1] // 2)
    y, x = np.ogrid[:image_shape[0], :image_shape[1]]
    mask = ((x - center[1]) ** 2 + (y - center[0]) ** 2 <= radius ** 2)
    return mask


def create_circular_image(img):
    # Convert back to NumPy array
    resized_img_array = np.array(img) / 255.0

    # Check if the image is grayscale (single channel)
    if len(resized_img_array.shape) == 2:
        # Expand the single channel to three channels
        resized_img_array = np.stack((resized_img_array,) * 3, axis=-1)

    # Extract RGB channels
    img_rgb = resized_img_array[:, :, :3]

    # Check if the resized image has an alpha channel
    if resized_img_array.shape[2] == 3:
        resized_img_array = np.dstack((img_rgb, np.ones((resized_img_array.shape[0], resized_img_array.shape[1]))))
    else:
        resized_img_array = np.dstack((img_rgb, resized_img_array[:, :, 3] / 255.0))

    # Create the circle mask
    circle_mask = create_circle_mask(resized_img_array)
    resized_img_array[~circle_mask, 3] = 0
    return resized_img_array


def create_circle_outline(size, hex_code):

    rgb_color = mcolors.hex2color(hex_code)

    # Create the square background image
    square_background = np.ones((size, size, 4))
    square_background[:, :, :3] = rgb_color

    # Create the circle mask
    circle_mask = create_circle_mask(square_background)
    square_background[~circle_mask, 3] = 0
    return square_background


def artist_image(filename, name, ax, x, y, outline, color, above):
    img = mpimg.imread(filename)
    size = 60
    outline_size = size + int(size / outline)
    font_size = int(size / 5)

    # Get the size of the axes in data coordinates
    ax_size_data = ax.get_xlim()[1] - ax.get_xlim()[0], ax.get_ylim()[1] - ax.get_ylim()[0]
    pixel_aspect_ratio = ax.get_window_extent().width / ax.get_window_extent().height

    # Calculate the size of one pixel in data coordinates for x and y axes
    one_pixel_x = ax_size_data[0] / ax.get_window_extent().width
    one_pixel_y = (ax_size_data[1] / ax.get_window_extent().height) * pixel_aspect_ratio

    x_left = x - ((size / 2) * one_pixel_x)  # x-axis left
    x_right = x + ((size / 2) * one_pixel_x)  # x-axis right
    y_bottom = y - ((size / 2) * one_pixel_y) # y-axis bottom
    y_top = y + ((size / 2) * one_pixel_y)  # y-axis top

    extent = [x_left, x_right, y_bottom, y_top]

    resized_img_array = create_circular_image(img)
    center = (x, y)
    circle_width = outline_size * one_pixel_x
    circle_height = outline_size * one_pixel_y

    # Create a circle patch with specified center, radius, and color
    circle = patches.Ellipse(center, circle_width, circle_height, color=color, fill=True, zorder=0)

    # Add the circle to the plot
    ax.add_patch(circle)
    ax.imshow(resized_img_array, extent=extent, aspect='auto', interpolation='antialiased')

    text_y = y + (.70 * size * one_pixel_y)
    if not above:
        text_y = y - (.70 * size * one_pixel_y)
    ax.text(x, text_y, name, ha='center', va='center', color='white', fontsize=font_size, font_properties=custom_font)


def create_music_card(ax, x, y, image_path, song_name, song_artist, title):
    ax.set_aspect('auto')
    rect_width = .9
    rect_height = 0.06
    padding = 0.03
    mutation = 0.5
    true_rect_height = rect_height + (padding*mutation)

    rounded_rectangle = patches.FancyBboxPatch((x, y), rect_width, rect_height, boxstyle='Round,pad=0.03,rounding_size=0', color=spotify_song_card, fill=True, mutation_scale=mutation)
    ax.add_patch(rounded_rectangle)

    # Load and add image
    img = plt.imread(image_path)

    zoom = (ax.get_window_extent().height * true_rect_height) / (img.shape[0])
    true_width = (img.shape[0] / ax.get_window_extent().width)*zoom

    imagebox = offsetbox.OffsetImage(img, zoom=zoom, resample=True, clip_path=rounded_rectangle)
    ab = offsetbox.AnnotationBbox(imagebox, (x + (true_width / 2.12), y + rect_height / 2), frameon=False, boxcoords="data", pad=0.0)

    # Create a shadow annotation box
    shadow_zoom = zoom * 1.05  # Adjust the shadow size if needed
    shadow_image = np.zeros_like(img)  # Create a black image (assuming img is a NumPy array)
    shadow_imagebox = offsetbox.OffsetImage(shadow_image, zoom=shadow_zoom, resample=True, clip_path=rounded_rectangle,
                                            alpha=0.3, cmap=plt.cm.gray)
    shadow_ab = offsetbox.AnnotationBbox(shadow_imagebox, (x + (true_width / 2.12), y + rect_height / 2), frameon=False,
                                         boxcoords="data", pad=0.0)
    ax.add_artist(shadow_ab)
    ax.add_artist(ab)

    ax.text(x-(rect_height/6.5), y + (rect_height*1.65), title, ha='left', va='center', color='white', fontsize=20, font_properties=custom_font)
    ax.text(x + (rect_width/3), y + (rect_height/1.5), song_name, ha='left', va='center', color='white', fontsize=15, font_properties=custom_font)
    ax.text(x + (rect_width/3), y, song_artist, ha='left', va='center', color='#8f8f8f', fontsize=12, font_properties=custom_font)


def spotify_pill(fig, ax):
    x0 = ax.get_position().x0 * 1600
    x1 = ax.get_position().x1 * 1600
    radius = 30
    x = ((x0 + x1)/2)-(radius*1.48)
    y = 963
    length = x1 - x0
    # Create a green ellipse
    ellipse = patches.Circle((x, y), radius, color=spotify_green, zorder=0)
    rectangle = patches.Rectangle((x, y-radius), length, (radius*2), color=spotify_green, zorder=0)
    ellipse2 = patches.Circle((x+length, y), radius, color=spotify_green, zorder=0)

    # Add the ellipse to the axis
    fig.patches.append(ellipse)
    fig.patches.append(rectangle)
    fig.patches.append(ellipse2)
    fig.text(((x-(radius*.4))/1600), (y-(radius*.5))/1000, 'Noted Songs', font_properties=custom_font, color='black', fontsize=30, zorder=10)


def main_graph(years, scores):
    threshold = 0.5
    width = 16
    height = 10
    dpi = 100

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(width, height), dpi=dpi, gridspec_kw={'width_ratios': [4, 1]})

    new_years = []
    for i in range(len(years) - 1):
        if (scores[i] < threshold and scores[i + 1] >= threshold) or (
                scores[i] >= threshold and scores[i + 1] < threshold):
            # Include steps only when crossing the threshold
            new_years.extend(np.arange(years[i], years[i + 1], 0.01))
        else:
            # Include the last value of the range even if not crossing the threshold
            new_years.append(years[i])

    new_years.append(years[-1])

    interpolated_values = np.interp(new_years, years, scores)

    # Plot average happiness of each year
    ax.plot([1940, 2026], [.5, .5], linestyle='dotted', color='white')
    for i in range(len(interpolated_values) - 1):
        color = spotify_green if interpolated_values[i] >= threshold and interpolated_values[i + 1] >= threshold else spotify_red
        ax.plot(new_years[i:i+2], interpolated_values[i:i+2], color=color, linewidth=4)

    ax.set_xlabel('Year', font_properties=custom_font, color='white', fontsize=15)
    ax.set_ylabel('Happiness Score', font_properties=custom_font, color='white', fontsize=15)
    ax.set_title('The Happiness of Music from 1946 to 2022.', font_properties=custom_font, color='white', fontsize=40, pad=15, loc='left')
    ax.tick_params(axis='both', labelcolor='white')
    ax.set_facecolor('#161616')
    ax.set_xlim(1942, 2026)
    ax.set_ylim(0.35, 0.75)

    colors = [spotify_green, spotify_red]
    labels = ['Positive Music Year', 'Negative Music Year']
    legend_lines = [Line2D([0], [0], marker='o', color=color, label=label, markersize=10, linestyle='None') for
                    color, label in zip(colors, labels)]
    legend = ax.legend(handles=legend_lines, loc='upper right')
    legend.get_frame().set_facecolor('#161616')
    legend.get_frame().set_edgecolor('black')
    legend.get_texts()[0].set_color('white')
    legend.get_texts()[1].set_color('white')
    legend.get_texts()[0].set_fontsize(20)
    legend.get_texts()[1].set_fontsize(20)
    legend.get_texts()[0].set_fontproperties(custom_font)
    legend.get_texts()[1].set_fontproperties(custom_font)
    legend.get_texts()[0].set_fontsize('large')
    legend.get_texts()[1].set_fontsize('large')
    for axis in ['top', 'bottom', 'left', 'right']:
        ax.spines[axis].set_linewidth(4)

    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\perry_como.jpg', 'Perry Como', ax, 1947, 0.603, 10, spotify_green, True)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\nat_king_cole.jpg', 'Nat King Cole', ax, 1953, 0.455, 10, spotify_red, False)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\elvis.jpg', 'Elvis', ax, 1956, 0.7, 10, spotify_green, True)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\beatles.jpg', 'The Beatles', ax, 1964, 0.7, 10, spotify_green, True)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\jackson_5.jpg', 'Jackson 5', ax, 1970, 0.575, 10, spotify_green, False)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\queen.jpg', 'Queen', ax, 1976, 0.69, 10, spotify_green, True)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\michael_jackson.jpg', 'Michael Jackson', ax, 1984, 0.655, 10, spotify_green, True)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\guns_n_roses.jpg', 'Guns N\' Roses', ax, 1988, 0.535, 10, spotify_green, False)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\britney_spears.jpg', 'Britney Spears', ax, 2000, 0.605, 10, spotify_green, True)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\taylor_swift.jpg', 'Taylor Swift', ax, 2008, 0.464, 10, spotify_red, False)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\PSY.jpg', 'PSY', ax, 2012, 0.558, 10, spotify_green, True)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\post_malone.jpg', 'Post Malone', ax, 2018, 0.395, 10, spotify_red, False)
    artist_image(r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\doja_cat.jpg', 'Doja Cat', ax, 2022, 0.527, 10, spotify_red, True)

    ax2.set_facecolor('#161616')
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.set_frame_on(True)
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    for axis in ['top', 'bottom', 'left', 'right']:
        ax2.spines[axis].set_linewidth(4)

    create_music_card(ax2, .05, .87, r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\Claudette.jpg', 'Claudette', 'The Everly Brothers', 'Most Positive Song')
    create_music_card(ax2, .05, .702, r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\Animals.jpg', 'Animals', 'Martin Garrix', 'Most Negative Song')
    create_music_card(ax2, .05, .534, r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\made me so very happy.jpg', 'You\'ve Made Me\nSo Very Happy',
                      'Blood, Sweat & Tears', 'Happiest Lyrics')
    create_music_card(ax2, .05, .366, r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\Ugly Kid Joe.jpg', 'Everything\nAbout You', 'Ugly Kid Joe',
                      'Saddest Lyrics')
    create_music_card(ax2, .05, .198, r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\Im gonna.jpg', 'I\'m Gonna Knock\nOn Your Door', 'Eddie Hodges', 'Happiest Sounding')
    create_music_card(ax2, .05, 0.03, r'C:\Users\13012\PycharmProjects\BillboardHot100\Images\My Heart.jpg', 'My Heart Will\nGo On', 'Celine Dion', 'Saddest Sounding')

    ax2.set_title('Information', font_properties=custom_font, color='white', fontsize=35, pad=15, loc='center', zorder=10)
    spotify_pill(fig, ax2)

    fig.patch.set_facecolor('#161616')
    fig.text(.995, 0.01, 'Sources: Billboard, Spotify, MusixMatch', verticalalignment='center', horizontalalignment='right', color='white', fontsize=10, font_properties=custom_font)

    plt.tight_layout()
    # 2026 update: save the generated graph image when running from the cleaned repo structure.
    output_path = r'C:\Users\13012\PycharmProjects\BillboardHot100\outputs\billboard_happiness_graph.png'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=dpi, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.show()
