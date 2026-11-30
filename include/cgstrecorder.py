#!/usr/bin/env python3
'''
The webcam recorded by GStreamer with the video processor of the Pi (Pi 3, Pi 4 : its decoder of
Motion-JPEG, its converter and its H.264 encoder), in place of ffmpeg (include/ccamera.py) : the
same files in the same folder, the rest of the game unchanged.

- seg_<epoch>.mkv : one second each, cut on the seconds of the clock and named after the second
  it starts at (as ffmpeg -segment_atclocktime -strftime), pictures of the webcam copied (never
  decoded) and sound
- last.jpg : the last picture, replaced in one piece
Exit codes : 0 stopped, 1 an error while recording (the webcam...), CANNOT_BUILD (3) the pipeline
cannot be built here.

- live_<n>.ts : one second each (from a keyframe), 640 x 480 H.264 with the flips (without the
  filter of the theme : see pipeline_text), and the sound in AAC

ffmpeg decodes the Motion-JPEG of the webcam with the processor (63 % of a core on a Pi 3 in
1280 x 960) : the whole recording took about a core in a game. With the decoder of the Pi, about
half of one (measured on a Pi 3 B+ : 47.6 % against 84 to 98 %).

Run by include/ccamera.py (Recorder) : python3 cgstrecorder.py --device ... ; --check : 0 if it
can run here (GStreamer for Python and the elements of the Pi). Its messages on stderr (the log of
the webcam). SIGINT, SIGTERM : stops (the files being written are left, the Recorder removes them).
'''
import argparse
import os
import signal
import sys
import time

# The elements of the Pi it needs (bcm2835-codec : not on a Pi 5, nor on a PC)
NEEDED = ('v4l2src', 'v4l2jpegdec', 'v4l2convert', 'v4l2h264enc', 'h264parse', 'splitmuxsink',
          'matroskamux', 'mpegtsmux', 'multifilesink', 'tee', 'alsasrc', 'avenc_aac', 'aacparse')
SHOWN_WIDTH, SHOWN_HEIGHT = 640, 480
# Exit code : the pipeline cannot be built here (an element, a link refused) : not worth trying
# again, the Recorder records by ffmpeg
CANNOT_BUILD = 3
# The flips : controls of the converter of the Pi (its ISP)
FLIPS = {'hflip': 'horizontal_flip', 'vflip': 'vertical_flip'}


def load_gst():
    import gi    # pylint: disable=import-outside-toplevel
    gi.require_version('Gst', '1.0')
    from gi.repository import Gst, GLib    # pylint: disable=import-outside-toplevel
    Gst.init(None)
    return Gst, GLib


def check():
    '''
    0 : GStreamer for Python and every element needed are here
    '''
    try:
        Gst, _GLib = load_gst()
    except (ImportError, ValueError) as error:
        print(f"GStreamer for Python missing : {error}", file=sys.stderr)
        return 1
    missing = [name for name in NEEDED if Gst.ElementFactory.find(name) is None]
    if missing:
        print(f"GStreamer : elements missing : {', '.join(missing)}", file=sys.stderr)
        return 1
    if not os.path.exists('/dev/video10'):
        print("GStreamer : no video processor of the Pi (/dev/video10)", file=sys.stderr)
        return 1
    return 0


def pipeline_text(args):
    '''
    The pipeline : the webcam split in three (live clips by the Pi, pictures copied in the seconds
    kept, the last picture), the sound in two (AAC for the live clips, PCM for the seconds kept)
    '''
    folder = args.dir
    video = (f"v4l2src device={args.device} do-timestamp=true ! "
             f"image/jpeg,width={args.width},height={args.height},framerate={args.fps}/1 ! tee name=t ")
    # Live clips : decoded, scaled, flipped (its converter) and encoded by the Pi ; a keyframe
    # every half second with the parameters of the stream (every file read alone or after
    # another). Without the filter of the theme (PNG over the clips) : laid by the processor in
    # GStreamer (compositor, gdkpixbufoverlay), the recording did not keep up with the webcam on
    # a Pi 3 ; the photos and the full size clips keep it (made apart, include/ccamera.py)
    flips = [flip for flip in args.flips.split(',') if flip in FLIPS]
    controls = ''.join(f",{FLIPS[flip]}=1" for flip in flips)
    live = (f"t. ! queue ! v4l2jpegdec ! v4l2convert{' extra-controls=controls' + controls if controls else ''} ! "
            f"video/x-raw,width={SHOWN_WIDTH},height={SHOWN_HEIGHT},format=I420 ! ")
    live += (f"v4l2h264enc extra-controls=\"controls,video_bitrate=2000000,"
             f"h264_i_frame_period={max(1, args.fps // 2)},repeat_sequence_header=1\" ! "
             "video/x-h264,level=(string)4 ! h264parse config-interval=-1 ! queue ! live.video ")
    kept = "t. ! queue ! seg.video "
    picture = "t. ! queue leaky=downstream max-size-buffers=2 ! multifilesink name=picture post-messages=true " \
              f"location={folder}/pic_%06d.jpg "
    sound = ''
    if args.sound:
        sound = ("alsasrc device=default do-timestamp=true ! audio/x-raw,channels=1 ! audioconvert ! "
                 "audioresample ! tee name=a "
                 "a. ! queue ! avenc_aac bitrate=96000 ! aacparse ! queue ! live.audio_0 "
                 "a. ! queue ! audioconvert ! audio/x-raw,format=S16LE ! queue ! seg.audio_0 ")
    sinks = (f"splitmuxsink name=live muxer=mpegtsmux max-size-time=1000000000 location={folder}/live_%06d.ts "
             f"splitmuxsink name=seg muxer=matroskamux max-size-time=0 location={folder}/seg_%06d.mkv ")
    return video + live + kept + picture + sound + sinks


def run(args):
    Gst, GLib = load_gst()
    loop = GLib.MainLoop()
    try:
        pipeline = Gst.parse_launch(pipeline_text(args))
    except GLib.Error as error:
        print(f"GStreamer : pipeline not built : {error.message}", file=sys.stderr, flush=True)
        return CANNOT_BUILD
    seg = pipeline.get_by_name('seg')
    result = {'code': 0}

    def seg_name(_sink, _fragment, *_rest):
        # The second it starts at : cut on the seconds of the clock (see split), its first
        # picture a few ms after (the second before the very first cut : its start)
        return f"{args.dir}/seg_{int(time.time() + 0.5) if seg_name.started else int(time.time())}.mkv"
    seg_name.started = False
    seg.connect('format-location-full', seg_name)

    def split():
        # The seconds kept cut on the seconds of the clock (every picture of the webcam is a
        # keyframe : the cut is at the next one)
        seg_name.started = True
        seg.emit('split-now')
        GLib.timeout_add(max(1, int((1 - time.time() % 1) * 1000)), split)
        return False

    def on_message(_bus, message):
        kind = message.type
        if kind == Gst.MessageType.ELEMENT:
            structure = message.get_structure()
            if structure is not None and structure.get_name() == 'GstMultiFileSink':
                # The picture written : it becomes the last one, in one piece
                try:
                    os.replace(structure.get_string('filename'), f"{args.dir}/last.jpg")
                except OSError:
                    pass
        elif kind == Gst.MessageType.ERROR:
            error, debug = message.parse_error()
            print(f"GStreamer : {error.message} ({debug})", file=sys.stderr, flush=True)
            result['code'] = 1
            loop.quit()
        elif kind == Gst.MessageType.EOS:
            loop.quit()

    bus = pipeline.get_bus()
    bus.add_signal_watch()
    bus.connect('message', on_message)

    def stop(*_args):
        loop.quit()
        return False
    for number in (signal.SIGINT, signal.SIGTERM):
        GLib.unix_signal_add(GLib.PRIORITY_HIGH, number, stop)

    if pipeline.set_state(Gst.State.PLAYING) == Gst.StateChangeReturn.FAILURE:
        print("GStreamer : the pipeline does not start (webcam busy, size not given in Motion-JPEG ?)",
              file=sys.stderr, flush=True)
        return 1
    GLib.timeout_add(max(1, int((1 - time.time() % 1) * 1000)), split)
    try:
        loop.run()
    finally:
        # No end of stream : the decoder of the Pi does not answer it (the files being written
        # are left, removed by the Recorder)
        pipeline.set_state(Gst.State.NULL)
    return result['code']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--device', default='/dev/video0')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=960)
    parser.add_argument('--fps', type=int, default=30)
    parser.add_argument('--dir', default='/dev/shm/raspydarts-camera')
    parser.add_argument('--sound', type=int, default=1)
    parser.add_argument('--flips', default='')
    args = parser.parse_args()
    if args.check:
        return check()
    return run(args)


if __name__ == '__main__':
    sys.exit(main())
