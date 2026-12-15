# import os
# from moviepy import ImageSequenceClip

# def images_to_video(image_folder, output_video, seconds_per_image=0.5):

#     image_extensions = (".png", ".jpg", ".jpeg")

#     images = sorted([
#         os.path.join(image_folder, img)
#         for img in os.listdir(image_folder)
#         if img.lower().endswith(image_extensions)
#     ])

#     if not images:
#         print(f"No images found in {image_folder}")
#         return

#     # Duration of each image
#     durations = [seconds_per_image] * len(images)

#     # Create video clip
#     clip = ImageSequenceClip(images, durations=durations)

#     # Export MP4 video
#     clip.write_videofile(output_video, codec="libx264", fps=24)

#     print(f"Saved video: {output_video}")


# if __name__ == "__main__":

#     # Desktop path
#     desktop = os.path.join(os.path.expanduser("~"), "Desktop")

#     # Main folder
#     base_folder = os.path.join(desktop, "heatflux_video2")

#     # Subfolders
#     absorbed_folder = os.path.join(base_folder, "absorbed")
#     incident_folder = os.path.join(base_folder, "incident")

#     # Output videos
#     absorbed_video = os.path.join(base_folder, "absorbed.mp4")
#     incident_video = os.path.join(base_folder, "incident.mp4")

#     # Create videos
#     images_to_video(
#         absorbed_folder,
#         absorbed_video,
#         seconds_per_image=0.05
#     )

#     images_to_video(
#         incident_folder,
#         incident_video,
#         seconds_per_image=0.05
#     )



import os
from datetime import datetime
from moviepy import ImageSequenceClip, TextClip, CompositeVideoClip


def images_to_video(
    image_folder,
    output_video,
    seconds_per_image=0.06,
    start_time="05:10",
    end_time="22:00"
):
    image_extensions = (".png", ".jpg", ".jpeg")

    images = sorted([
        os.path.join(image_folder, img)
        for img in os.listdir(image_folder)
        if img.lower().endswith(image_extensions)
    ])

    if not images:
        print(f"No images found in {image_folder}")
        return

    durations = [seconds_per_image] * len(images)

    # Base image video
    clip = ImageSequenceClip(images, durations=durations)

    # Clock range
    start_clock = datetime.strptime(start_time, "%H:%M")
    end_clock = datetime.strptime(end_time, "%H:%M")

    text_clips = []
    total_images = len(images)

    for i in range(total_images):
        if total_images == 1:
            progress = 0
        else:
            progress = i / (total_images - 1)

        current_clock = start_clock + progress * (end_clock - start_clock)
        time_text = current_clock.strftime("%H:%M")

        txt = TextClip(
            text=time_text,           # removed "Time: "
            font="/Library/Fonts/Impact.ttf",
            font_size=30,             # smaller so it stays in frame
            color="white",
            #bg_color="black",
            size=(200, 50),           # fixed size for better visibility
            stroke_color="black",
            stroke_width=2
        )
        txt = (
            txt.with_position((-50, 0))
            .with_start(i * seconds_per_image)
            .with_duration(seconds_per_image)
            .with_layer_index(10)  # forces it on top
        )

        text_clips.append(txt)

    final = CompositeVideoClip([clip] + text_clips, size=clip.size)

    final.write_videofile(output_video, codec="libx264", fps=24)

    print(f"Saved video: {output_video}")


if __name__ == "__main__":

    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    base_folder = os.path.join(desktop, "rgb2")

    rgb_folder = os.path.join(desktop, "rgb2")
    # absorbed_folder = os.path.join(base_folder, "absorbed")
    # incident_folder = os.path.join(base_folder, "incident")

    rgb_video = os.path.join(base_folder, "rgb2_video.mp4")
    # absorbed_video = os.path.join(base_folder, "absorbed_with_time.mp4")
    # incident_video = os.path.join(base_folder, "incident_with_time.mp4")

    images_to_video(
        rgb_folder,
        rgb_video,
        seconds_per_image=0.06,
        start_time="05:12",
        end_time="22:00"
    )

    # images_to_video(
    #     incident_folder,
    #     incident_video,
    #     seconds_per_image=0.05,
    #     start_time="05:12",
    #     end_time="22:00"
    # )