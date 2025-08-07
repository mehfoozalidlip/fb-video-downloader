from flask import Flask, render_template, request, jsonify
import yt_dlp
import logging
import traceback

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)

@app.route('/', methods=['GET', 'POST'])
def index():
    download_link = None
    video_title = None
    thumbnail_url = None
    error = None

    if request.method == 'POST':
        video_url = request.form.get('url')
        if not video_url:
            error = "Kripya ek valid URL daalein."
        else:
            try:
                # yt-dlp ke options set karein
                ydl_opts = {
                    'format': 'best',
                    'quiet': True,
                    'no_warnings': True,
                    'force_generic_extractor': True,
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(video_url, download=False)
                    
                    download_link = None
                    
                    # Sabse acchi video aur audio quality ka URL dhoondhe
                    if 'url' in info:
                        download_link = info['url']
                    elif 'formats' in info:
                        # Fallback: Aisa format dhoondhe jismein video aur audio dono hon
                        for f in info['formats']:
                            if 'acodec' in f and f['acodec'] != 'none' and 'vcodec' in f and f['vcodec'] != 'none':
                                download_link = f['url']
                                break
                        # Agar koi merged format na mile to sabse accha format chunein
                        if not download_link and info['formats']:
                            download_link = info['formats'][0]['url']
                    
                    video_title = info.get('title', 'Facebook Video')
                    thumbnail_url = info.get('thumbnail', None)

            except Exception as e:
                logging.error(f"Error processing URL: {video_url}")
                logging.error(traceback.format_exc())
                error = f"Koi galti ho gayi: {e}. Kripya sahi URL daalein."

    return render_template('index.html', 
                           download_link=download_link, 
                           video_title=video_title, 
                           thumbnail_url=thumbnail_url,
                           error=error)

if __name__ == '__main__':
    app.run(debug=True)