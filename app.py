"""
=============================================================================
YouDow - Modern YouTube Video & Audio Yükləyicisi
Müəllif: Full-Stack Desktop Specialist
Texnologiyalar: Python, CustomTkinter, yt-dlp, FFmpeg, Pillow, Mutagen
Dillər: Azərbaycan dili (AZ), English (EN), Türkçe (TR)
Xüsusiyyətlər: Multi-URL Yükləmə (Eyni anda 99 linkə qədər), MP3 Albom Şəkli
               və ID3 tag inteqrasiyası, Format/Keyfiyyət seçimi,
               Fərdi fayl adı, Təhlükəsiz qovluq çıxarışı
=============================================================================
"""

import os
import sys
import shutil
import subprocess
import threading
import time
import re
import urllib.request
from io import BytesIO
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

try:
    import yt_dlp
except ImportError:
    yt_dlp = None


# =============================================================================
# Çoxdillilik Lüğəti (Internationalization / i18n Dictionary)
# =============================================================================

LANGUAGES = {
    "az": {
        "code": "az",
        "name": "Azərbaycan",
        "subtitle": "YouTube-dan yüksək sürətli Video və Audio yükləyici",
        "lang_label": "Dil:",
        "theme_label": "Tema:",
        "theme_dark": "Qaranlıq (Dark)",
        "theme_light": "İşıqlı (Light)",
        "theme_system": "Sistem",
        "url_label": "YouTube Video və ya Playlist Linki:",
        "url_placeholder": "https://www.youtube.com/watch?v=... və ya Playlist linkini bura yapışdırın",
        "multi_mode_switch": "⚡ Çoxlu Yükləmə (Multi-URL)",
        "add_url_tooltip": "➕ Link Əlavə Et (Maks: 99)",
        "batch_paste_btn": "📋 Toplu Yapışdır",
        "clear_all_urls_btn": "🗑 Təmizlə",
        "max_urls_reached": "Maksimum 99 link əlavə edilə bilər!",
        "multi_hint": "*Çoxlu rejimdə hər bir fayl öz orijinal YouTube adı ilə saxlanılacaq",
        "paste_btn": "📋 Yapışdır",
        "clear_btn": "✖ Təmizlə",
        "fetch_btn": "🔍 Məlumatı Al",
        "preview_empty": "Link daxil edin və ya 'Məlumatı Al' düyməsini sıxın",
        "preview_loading": "⏳ Məlumatlar YouTube-dan gətirilir, zəhmət olmasa gözləyin...",
        "preview_error": "Məlumat gətirilərkən xəta baş verdi.",
        "channel_prefix": "Kanal: ",
        "duration_prefix": "Müddət: ",
        "views_prefix": " • Baxış: ",
        "type_single": "Tək Video",
        "type_playlist": "Playlist",
        "video_count_prefix": "Video Sayı: ",
        "filename_label": "Faylın Saxlanılacaq Adı (İstəyinizə görə dəyişdirə bilərsiniz):",
        "filename_hint": "*Boş saxlasanız, YouTube-dakı orijinal başlıq istifadə ediləcək",
        "filename_placeholder": "Fayl üçün istədiyiniz xüsusi adı daxil edin...",
        "reset_btn": "↺ Orijinal Ad",
        "mode_label": "Yükləmə Rejimi:",
        "mode_video": "🎬 Video Yüklə",
        "mode_audio": "🎵 Yalnız Səs (Audio)",
        "video_quality_label": "Video Keyfiyyəti:",
        "video_format_label": "Konteyner / Format:",
        "audio_format_label": "Audio Formatı:",
        "audio_bitrate_label": "Audio Bitreyti:",
        "quality_best": "Ən Yüksək (Best)",
        "bitrate_320": "320 kbps (Ən yüksək)",
        "bitrate_256": "256 kbps",
        "bitrate_192": "192 kbps (Standart)",
        "bitrate_128": "128 kbps",
        "playlist_checkbox": "Əgər playlist linkidirsə, bütün videoları yüklə",
        "subtitles_checkbox": "Altyazıları yüklə (mövcuddursa)",
        "album_art_checkbox": "🎵 Albom qapağını (şəklini) MP3-ə əlavə et",
        "whatsapp_checkbox": "📱 WhatsApp Uyğun (H.264 + AAC)",
        "dest_label": "Saxlanılacaq Qovluq (İstənilən Qovluğu Seçə Bilərsiniz):",
        "browse_btn": "📂 Qovluq Seç",
        "open_dir_btn": "🚀 Qovluğu Aç",
        "status_ready": "Hazırdır. Yükləməyə başlamaq üçün link daxil edin.",
        "status_fetching": "Video məlumatları yüklənir...",
        "status_fetched": "Məlumatlar əldə edildi. İstəsəniz fayl adını dəyişib yükləməyə başlaya bilərsiniz.",
        "status_preparing": "Yükləmə parametrləri hazırlanır...",
        "status_downloading": "Yüklənir: ",
        "status_converting": "Fayl endirildi! FFmpeg konvertasiyası / birləşdirilməsi aparılır...",
        "status_done": "🎉 Yükləmə uğurla tamamlandı!",
        "status_cancelled": "Yükləmə dayandırıldı.",
        "status_error": "Yükləmə zamanı xəta yarandı!",
        "batch_status": "[{current}/{total}] Yüklənir: ",
        "batch_done_status": "🎉 Çoxlu yükləmə tamamlandı! ({success}/{total} uğurlu)",
        "batch_complete_msg": "{success}/{total} fayl uğurla yükləndi!\n\nSaxlanılan qovluğu açmaq istəyirsiniz?",
        "size_label": "Həcm: ",
        "speed_label": "Sürət: ",
        "eta_label": "Qalan Vaxt: ",
        "download_btn": "⬇  Yükləməyə Başla",
        "cancel_btn": "⛔ Dayandır",
        "log_header": "Əməliyyat Tarixçəsi (Canlı Log):",
        "ffmpeg_active": "FFmpeg: Aktiv [✔]",
        "ffmpeg_missing": "FFmpeg: Tapılmadı [!] (Video birləşdirmə məhdud ola bilər)",
        "warn_title": "Xəbərdarlıq",
        "warn_enter_url": "Zəhmət olmasa ən azı bir YouTube linki daxil edin!",
        "warn_no_dir": "Qeyd olunan qovluq mövcud deyil.",
        "error_title": "Xəta",
        "complete_title": "Tamamlandı!",
        "complete_msg": "Fayl uğurla yükləndi!\n\nSaxlanılan qovluğu açmaq istəyirsiniz?",
        "cancel_info_title": "Məlumat",
        "cancel_info_msg": "Yükləmə prosesi uğurla dayandırıldı.",
    },
    "en": {
        "code": "en",
        "name": "English",
        "subtitle": "High-speed YouTube Video & Audio Downloader",
        "lang_label": "Language:",
        "theme_label": "Theme:",
        "theme_dark": "Dark",
        "theme_light": "Light",
        "theme_system": "System",
        "url_label": "YouTube Video or Playlist URL:",
        "url_placeholder": "https://www.youtube.com/watch?v=... or paste playlist link here",
        "multi_mode_switch": "⚡ Multi-Download (Batch URLs)",
        "add_url_tooltip": "➕ Add URL (Max: 99)",
        "batch_paste_btn": "📋 Batch Paste",
        "clear_all_urls_btn": "🗑 Clear All",
        "max_urls_reached": "Maximum 99 URLs can be added!",
        "multi_hint": "*In multi mode, files will be saved with their original YouTube titles",
        "paste_btn": "📋 Paste",
        "clear_btn": "✖ Clear",
        "fetch_btn": "🔍 Get Info",
        "preview_empty": "Enter a link or click 'Get Info'",
        "preview_loading": "⏳ Fetching metadata from YouTube, please wait...",
        "preview_error": "Failed to fetch video information.",
        "channel_prefix": "Channel: ",
        "duration_prefix": "Duration: ",
        "views_prefix": " • Views: ",
        "type_single": "Single Video",
        "type_playlist": "Playlist",
        "video_count_prefix": "Videos: ",
        "filename_label": "Save File Name (Optional customization):",
        "filename_hint": "*Leave empty to use original YouTube title",
        "filename_placeholder": "Enter your custom file name here...",
        "reset_btn": "↺ Original Title",
        "mode_label": "Download Mode:",
        "mode_video": "🎬 Download Video",
        "mode_audio": "🎵 Audio Only",
        "video_quality_label": "Video Quality:",
        "video_format_label": "Container / Format:",
        "audio_format_label": "Audio Format:",
        "audio_bitrate_label": "Audio Bitrate:",
        "quality_best": "Best Available",
        "bitrate_320": "320 kbps (Highest)",
        "bitrate_256": "256 kbps",
        "bitrate_192": "192 kbps (Standard)",
        "bitrate_128": "128 kbps",
        "playlist_checkbox": "If playlist link, download all videos",
        "subtitles_checkbox": "Download subtitles (if available)",
        "album_art_checkbox": "🎵 Embed album cover into MP3/Audio",
        "whatsapp_checkbox": "📱 WhatsApp Compatible (H.264 + AAC)",
        "dest_label": "Save Directory (Select Any Folder):",
        "browse_btn": "📂 Browse",
        "open_dir_btn": "🚀 Open Folder",
        "status_ready": "Ready. Enter a link to start downloading.",
        "status_fetching": "Fetching video details...",
        "status_fetched": "Metadata loaded. You can customize the file name and start downloading.",
        "status_preparing": "Preparing download parameters...",
        "status_downloading": "Downloading: ",
        "status_converting": "Download finished! FFmpeg post-processing / merging...",
        "status_done": "🎉 Download completed successfully!",
        "status_cancelled": "Download was cancelled.",
        "status_error": "An error occurred during download!",
        "batch_status": "[{current}/{total}] Downloading: ",
        "batch_done_status": "🎉 Multi-download completed! ({success}/{total} succeeded)",
        "batch_complete_msg": "{success}/{total} files downloaded successfully!\n\nWould you like to open the destination folder?",
        "size_label": "Size: ",
        "speed_label": "Speed: ",
        "eta_label": "ETA: ",
        "download_btn": "⬇  Start Download",
        "cancel_btn": "⛔ Cancel",
        "log_header": "Activity History (Live Log):",
        "ffmpeg_active": "FFmpeg: Active [✔]",
        "ffmpeg_missing": "FFmpeg: Not Found [!] (Video merging may be limited)",
        "warn_title": "Warning",
        "warn_enter_url": "Please enter at least one valid YouTube URL!",
        "warn_no_dir": "The specified folder does not exist.",
        "error_title": "Error",
        "complete_title": "Completed!",
        "complete_msg": "File downloaded successfully!\n\nWould you like to open the destination folder?",
        "cancel_info_title": "Information",
        "cancel_info_msg": "Download was successfully cancelled.",
    },
    "tr": {
        "code": "tr",
        "name": "Türkçe",
        "subtitle": "YouTube Yüksek Hızlı Video ve Ses İndirici",
        "lang_label": "Dil:",
        "theme_label": "Tema:",
        "theme_dark": "Karanlık (Dark)",
        "theme_light": "Aydınlık (Light)",
        "theme_system": "Sistem",
        "url_label": "YouTube Video veya Oynatma Listesi Bağlantısı:",
        "url_placeholder": "https://www.youtube.com/watch?v=... veya oynatma listesi linkini yapıştırın",
        "multi_mode_switch": "⚡ Çoklu İndirme (Çoklu URL)",
        "add_url_tooltip": "➕ Bağlantı Ekle (Maks: 99)",
        "batch_paste_btn": "📋 Toplu Yapıştır",
        "clear_all_urls_btn": "🗑 Temizle",
        "max_urls_reached": "En fazla 99 bağlantı eklenebilir!",
        "multi_hint": "*Çoklu modda dosyalar orijinal YouTube başlıkları ile kaydedilir",
        "paste_btn": "📋 Yapıştır",
        "clear_btn": "✖ Temizle",
        "fetch_btn": "🔍 Bilgileri Getir",
        "preview_empty": "Bağlantı girin veya 'Bilgileri Getir' butonuna tıklayın",
        "preview_loading": "⏳ Bilgiler YouTube üzerinden alınıyor, lütfen bekleyin...",
        "preview_error": "Video bilgileri alınırken hata oluştu.",
        "channel_prefix": "Kanal: ",
        "duration_prefix": "Süre: ",
        "views_prefix": " • İzlenme: ",
        "type_single": "Tek Video",
        "type_playlist": "Oynatma Listesi",
        "video_count_prefix": "Video Sayısı: ",
        "filename_label": "Kaydedilecek Dosya Adı (İsteğe bağlı):",
        "filename_hint": "*Boş bırakırsanız orijinal YouTube başlığı kullanılır",
        "filename_placeholder": "Dosya için istediğiniz özel adı yazın...",
        "reset_btn": "↺ Orijinal Ad",
        "mode_label": "İndirme Modu:",
        "mode_video": "🎬 Video İndir",
        "mode_audio": "🎵 Sadece Ses (Audio)",
        "video_quality_label": "Video Kalitesi:",
        "video_format_label": "Format / Kapsayıcı:",
        "audio_format_label": "Ses Formatı:",
        "audio_bitrate_label": "Ses Bit Hızı:",
        "quality_best": "En Yüksek (Best)",
        "bitrate_320": "320 kbps (En yüksek)",
        "bitrate_256": "256 kbps",
        "bitrate_192": "192 kbps (Standart)",
        "bitrate_128": "128 kbps",
        "playlist_checkbox": "Oynatma listesi bağlantısı ise tüm videoları indir",
        "subtitles_checkbox": "Altyazıları indir (varsa)",
        "album_art_checkbox": "🎵 Albüm kapağını (resmini) MP3'e ekle",
        "whatsapp_checkbox": "📱 WhatsApp Uyumlu (H.264 + AAC)",
        "dest_label": "Kayıt Klasörü (İstediğiniz Klasörü Seçebilirsiniz):",
        "browse_btn": "📂 Klasör Seç",
        "open_dir_btn": "🚀 Klasörü Aç",
        "status_ready": "Hazır. İndirmeye başlamak için bir bağlantı girin.",
        "status_fetching": "Video bilgileri alınıyor...",
        "status_fetched": "Bilgiler getirildi. İsterseniz dosya adını değiştirip indirmeyi başlatabilirsiniz.",
        "status_preparing": "İndirme parametreleri hazırlanıyor...",
        "status_downloading": "İndiriliyor: ",
        "status_converting": "Dosya indirildi! FFmpeg dönüştürme / birleştirme yapılıyor...",
        "status_done": "🎉 İndirme başarıyla tamamlandı!",
        "status_cancelled": "İndirme iptal edildi.",
        "status_error": "İndirme sırasında bir hata oluştu!",
        "batch_status": "[{current}/{total}] İndiriliyor: ",
        "batch_done_status": "🎉 Çoklu indirme tamamlandı! ({success}/{total} başarılı)",
        "batch_complete_msg": "{success}/{total} dosya başarıyla indirildi!\n\nKayıt klasörünü açmak ister misiniz?",
        "size_label": "Boyut: ",
        "speed_label": "Hız: ",
        "eta_label": "Kalan Süre: ",
        "download_btn": "⬇  İndirmeyi Başlat",
        "cancel_btn": "⛔ İptal Et",
        "log_header": "İşlem Geçmişi (Canlı Günlük):",
        "ffmpeg_active": "FFmpeg: Aktif [✔]",
        "ffmpeg_missing": "FFmpeg: Bulunamadı [!] (Video birleştirme sınırlı olabilir)",
        "warn_title": "Uyarı",
        "warn_enter_url": "Lütfen en az bir geçerli YouTube bağlantısı girin!",
        "warn_no_dir": "Belirtilen klasör mevcut değil.",
        "error_title": "Hata",
        "complete_title": "Tamamlandı!",
        "complete_msg": "Dosya başarıyla indirildi!\n\nKayıt klasörünü açmak ister misiniz?",
        "cancel_info_title": "Bilgi",
        "cancel_info_msg": "İndirme işlemi başarıyla durduruldu.",
    }
}


# =============================================================================
# Köməkçi Funksiyalar (Utils & Helpers)
# =============================================================================

def get_base_dir():
    """Tətbiqin icra olunduğu əsas qovluğu qaytarır (PyInstaller dəstəkli)."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_ffmpeg_path():
    """
    FFmpeg icra faylının yolunu müəyyən edir:
    1. PyInstaller müvəqqəti qovluğu (_MEIPASS)
    2. Tətbiqin yerləşdiyi qovluq və ya 'bin' alt qovluğu
    3. Əməliyyat sisteminin PATH mühit dəyişəni
    """
    if hasattr(sys, '_MEIPASS'):
        bundle_ffmpeg = os.path.join(sys._MEIPASS, "ffmpeg.exe")
        if os.path.exists(bundle_ffmpeg):
            return bundle_ffmpeg

    base_dir = get_base_dir()

    local_ffmpeg = os.path.join(base_dir, "ffmpeg.exe")
    if os.path.exists(local_ffmpeg):
        return local_ffmpeg

    bin_ffmpeg = os.path.join(base_dir, "bin", "ffmpeg.exe")
    if os.path.exists(bin_ffmpeg):
        return bin_ffmpeg

    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg

    return None


def get_ffprobe_path():
    """FFprobe icra faylının yolunu müəyyən edir."""
    if hasattr(sys, '_MEIPASS'):
        bundle_ffprobe = os.path.join(sys._MEIPASS, "ffprobe.exe")
        if os.path.exists(bundle_ffprobe):
            return bundle_ffprobe

    base_dir = get_base_dir()
    for candidate in [
        os.path.join(base_dir, "ffprobe.exe"),
        os.path.join(base_dir, "bin", "ffprobe.exe"),
        shutil.which("ffprobe"),
    ]:
        if candidate and os.path.exists(candidate):
            return candidate
    return None


def sanitize_filename(name):
    """
    Windows əməliyyat sistemində fayl adında qadağan olunmuş simvolları
    təmizləyir (\ / : * ? " < > |) və təhlükəsiz fayl adına çevirir.
    """
    if not name:
        return ""
    cleaned = re.sub(r'[\\/*?:"<>|]', '_', name)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip('. ')
    return cleaned[:160]


def format_bytes(bytes_num):
    """Baytları insan oxuya bilən formata (KB, MB, GB) çevirir."""
    if not bytes_num or bytes_num <= 0:
        return "0 MB"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_num < 1024.0:
            return f"{bytes_num:.2f} {unit}"
        bytes_num /= 1024.0
    return f"{bytes_num:.2f} PB"


def format_seconds(seconds):
    """Saniyələri 'MM:SS' və ya 'HH:MM:SS' formatına salır."""
    if seconds is None or seconds < 0:
        return "--:--"
    seconds = int(seconds)
    mins, secs = divmod(seconds, 60)
    hours, mins = divmod(mins, 60)
    if hours > 0:
        return f"{hours:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


# =============================================================================
# Xüsusi yt-dlp Logger Sinfi
# =============================================================================

class YTDLPLogger:
    """yt-dlp konsol çıxışlarını tutub GUI log pəncərəsinə yönləndirir."""
    def __init__(self, log_callback):
        self.log_callback = log_callback

    def debug(self, msg):
        if msg.startswith('[download]') or msg.startswith('[ExtractAudio]') or msg.startswith('[Merger]') or msg.startswith('[ThumbnailsConvertor]') or msg.startswith('[EmbedThumbnail]'):
            self.log_callback(f"[MƏLUMAT] {msg}")

    def info(self, msg):
        self.log_callback(f"[MƏLUMAT] {msg}")

    def warning(self, msg):
        self.log_callback(f"[XƏBƏRDARLIQ] {msg}")

    def error(self, msg):
        self.log_callback(f"[XƏTA] {msg}")


_PP_BASE = yt_dlp.postprocessor.PostProcessor if yt_dlp else object


class WhatsAppCompatPostProcessor(_PP_BASE):
    """
    MP4 faylının WhatsApp (və mobil cihazlar) tərəfindən problemsiz qəbul edilməsi üçün
    video (H.264 / yuv420p) və səs (AAC) kodeklərini yoxlayır, ehtiyac olduqda
    avtomatik konvertasiya edib faststart (moov atom) əlavə edir.
    """
    def __init__(self, ffmpeg_bin, ffprobe_bin, log_callback):
        if yt_dlp:
            super().__init__()
        self.ffmpeg_bin = ffmpeg_bin
        self.ffprobe_bin = ffprobe_bin
        self.log_callback = log_callback

    def _probe_streams(self, filepath, information):
        vcodec = (information.get('vcodec') or '').lower()
        acodec = (information.get('acodec') or '').lower()
        pix_fmt = ''

        if self.ffprobe_bin:
            flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            try:
                v_out = subprocess.check_output(
                    [
                        self.ffprobe_bin, '-v', 'error', '-select_streams', 'v:0',
                        '-show_entries', 'stream=codec_name,pix_fmt',
                        '-of', 'default=noprint_wrappers=1:nokey=1', filepath
                    ],
                    stderr=subprocess.DEVNULL,
                    creationflags=flags,
                    text=True,
                ).strip().splitlines()
                if len(v_out) >= 1:
                    vcodec = v_out[0].strip().lower()
                if len(v_out) >= 2:
                    pix_fmt = v_out[1].strip().lower()

                a_out = subprocess.check_output(
                    [
                        self.ffprobe_bin, '-v', 'error', '-select_streams', 'a:0',
                        '-show_entries', 'stream=codec_name',
                        '-of', 'default=noprint_wrappers=1:nokey=1', filepath
                    ],
                    stderr=subprocess.DEVNULL,
                    creationflags=flags,
                    text=True,
                ).strip().splitlines()
                acodec = a_out[0].strip().lower() if a_out else 'none'
            except Exception:
                pass

        return vcodec, pix_fmt, acodec

    def run(self, information):
        filepath = information.get('filepath')
        if not filepath or not os.path.exists(filepath) or not filepath.lower().endswith('.mp4'):
            return [], information

        if not self.ffmpeg_bin:
            return [], information

        vcodec, pix_fmt, acodec = self._probe_streams(filepath, information)

        v_ok = (vcodec == 'h264' or vcodec.startswith('avc1')) and (not pix_fmt or pix_fmt == 'yuv420p')
        a_ok = (acodec in ('aac', 'none', '') or acodec.startswith('mp4a'))

        if v_ok and a_ok:
            return [], information

        self.log_callback(
            f"[WhatsApp] Kodek uyğunlaşdırılır ({vcodec or '?'} / {acodec or '?'}) -> H.264 + AAC..."
        )

        temp_out = filepath + ".wa_tmp.mp4"
        cmd = [self.ffmpeg_bin, '-y', '-i', filepath]

        if v_ok:
            cmd.extend(['-c:v', 'copy'])
        else:
            cmd.extend([
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                '-profile:v', 'high', '-level', '4.1',
                '-preset', 'veryfast', '-crf', '22',
            ])

        if a_ok:
            cmd.extend(['-c:a', 'copy'])
        else:
            cmd.extend(['-c:a', 'aac', '-b:a', '192k', '-ac', '2'])

        cmd.extend(['-movflags', '+faststart', temp_out])

        flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        try:
            res = subprocess.run(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                creationflags=flags,
                text=True,
            )
            if res.returncode == 0 and os.path.exists(temp_out) and os.path.getsize(temp_out) > 0:
                os.replace(temp_out, filepath)
                self.log_callback("[WhatsApp] Video H.264 + AAC formatına uğurla uyğunlaşdırıldı [✔]")
            else:
                if os.path.exists(temp_out):
                    os.remove(temp_out)
                self.log_callback("[XƏBƏRDARLIQ] WhatsApp uyğunlaşdırması alınmadı, orijinal MP4 saxlanıldı.")
        except Exception as e:
            if os.path.exists(temp_out):
                os.remove(temp_out)
            self.log_callback(f"[XƏBƏRDARLIQ] WhatsApp konvertasiya xətası: {e}")

        return [], information


# =============================================================================
# Əsas Tətbiq İnterfeysi (GUI)
# =============================================================================

class YouDowApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Pəncərənin əsas parametrləri
        self.title("YouDow - Modern YouTube Downloader")
        self.geometry("960x850")
        self.minsize(860, 740)

        # Standart görünüş rejimi və rəng teması
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Cari dil (Standart: Azərbaycan dili)
        self.current_lang = "az"

        # Multi-URL vəziyyətləri (Maksimum 99 link)
        self.multi_mode_var = ctk.BooleanVar(value=False)
        self.max_urls = 99
        self.url_entries = []
        self.url_row_frames = []
        self.current_download_index = 0
        self.total_download_count = 0

        # Albom şəkli (Cover Art) və WhatsApp uyğunluğu vəziyyətləri
        self.album_art_var = ctk.BooleanVar(value=True)
        self.whatsapp_compat_var = ctk.BooleanVar(value=True)

        # Proqram vəziyyətləri (State variables)
        self.download_thread = None
        self.fetch_thread = None
        self.is_downloading = False
        self.cancel_requested = False
        self.current_video_info = None
        self.original_video_title = ""

        # Standart yükləmə qovluğu (İstifadəçinin "Downloads" qovluğu)
        default_download_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        self.output_dir_var = ctk.StringVar(value=default_download_dir)
        self.custom_filename_var = ctk.StringVar(value="")

        # UI Elementlərinin qurulması
        self._setup_ui()
        self._apply_language(self.current_lang)
        self._check_ffmpeg_status()

    def t(self, key):
        """Cari dildə tərcümə mətnini qaytarır."""
        return LANGUAGES.get(self.current_lang, LANGUAGES["az"]).get(key, "")

    # -------------------------------------------------------------------------
    # UI Tərtibatı və Komponentləri
    # -------------------------------------------------------------------------
    def _setup_ui(self):
        # Əsas konteyner (Scrollable Frame)
        self.main_container = ctk.CTkScrollableFrame(self, corner_radius=0, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=15)

        # 1. Başlıq, Dil və Tema Keçidi
        self._create_header_section()

        # 2. URL Daxil Etmə Bölməsi (Multi-URL dəstəkli - 99 linkədək)
        self._create_url_section()

        # 3. Video Məlumatı / Önizləmə Kartı (Preview Card)
        self._create_preview_section()

        # 4. Fərdi Fayl Adı Təyinetmə Bölməsi (Custom Filename)
        self._create_filename_section()

        # 5. Yükləmə Format və Keyfiyyət Seçimləri
        self._create_options_section()

        # 6. Saxlanma Qovluğu Seçimi (Directory)
        self._create_destination_section()

        # 7. Gedişat və İrəliləyiş Göstəricisi (Progress Bar)
        self._create_progress_section()

        # 8. Əməliyyat Düymələri (Start / Cancel)
        self._create_action_buttons()

        # 9. Canlı Log və Status Konsolu
        self._create_log_section()

    def _create_header_section(self):
        header_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))

        title_box = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_box.pack(side="left")

        app_title = ctk.CTkLabel(
            title_box,
            text="⚡ YouDow",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=("#1f538d", "#3a86ff")
        )
        app_title.pack(anchor="w")

        self.app_subtitle = ctk.CTkLabel(
            title_box,
            text=self.t("subtitle"),
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.app_subtitle.pack(anchor="w")

        # Sağ tərəfdə Dil və Tema idarəetmə paneli
        controls_box = ctk.CTkFrame(header_frame, fg_color="transparent")
        controls_box.pack(side="right", anchor="e")

        # Dil Seçimi
        self.lang_label = ctk.CTkLabel(controls_box, text=self.t("lang_label"), font=ctk.CTkFont(size=12))
        self.lang_label.pack(side="left", padx=(0, 6))

        self.lang_menu = ctk.CTkOptionMenu(
            controls_box,
            values=["Azərbaycan", "English", "Türkçe"],
            command=self._on_language_changed,
            width=115
        )
        self.lang_menu.set("Azərbaycan")
        self.lang_menu.pack(side="left", padx=(0, 16))

        # Tema Seçimi
        self.theme_label = ctk.CTkLabel(controls_box, text=self.t("theme_label"), font=ctk.CTkFont(size=12))
        self.theme_label.pack(side="left", padx=(0, 6))

        self.theme_switch = ctk.CTkOptionMenu(
            controls_box,
            values=["Qaranlıq (Dark)", "İşıqlı (Light)", "Sistem"],
            command=self._change_theme,
            width=125
        )
        self.theme_switch.set("Qaranlıq (Dark)")
        self.theme_switch.pack(side="left")

    def _create_url_section(self):
        url_frame = ctk.CTkFrame(self.main_container, corner_radius=12)
        url_frame.pack(fill="x", pady=(0, 12), padx=5)

        url_inner = ctk.CTkFrame(url_frame, fg_color="transparent")
        url_inner.pack(fill="x", padx=15, pady=12)

        # Başlıq və Çoxlu Yükləmə Rejimi Switch-i
        url_header_row = ctk.CTkFrame(url_inner, fg_color="transparent")
        url_header_row.pack(fill="x", pady=(0, 6))

        self.url_lbl = ctk.CTkLabel(
            url_header_row,
            text=self.t("url_label"),
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.url_lbl.pack(side="left")

        # Sağ tərəfdə Çoxlu Yükləmə Seçicisi və Sayğac (Maks: 99)
        multi_box = ctk.CTkFrame(url_header_row, fg_color="transparent")
        multi_box.pack(side="right")

        self.url_count_badge = ctk.CTkLabel(
            multi_box,
            text="(1/99)",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#1f538d", "#3a86ff")
        )

        self.multi_mode_switch = ctk.CTkSwitch(
            multi_box,
            text=self.t("multi_mode_switch"),
            variable=self.multi_mode_var,
            command=self._on_multi_mode_toggle,
            font=ctk.CTkFont(size=12)
        )
        self.multi_mode_switch.pack(side="left", padx=(0, 8))

        # URL Giriş Sətirləri üçün Konteyner
        self.url_container = ctk.CTkFrame(url_inner, fg_color="transparent")
        self.url_container.pack(fill="x")

        # 1-ci Əsas URL Sətri
        self.first_input_row = ctk.CTkFrame(self.url_container, fg_color="transparent")
        self.first_input_row.pack(fill="x")

        self.url_entry = ctk.CTkEntry(
            self.first_input_row,
            placeholder_text=self.t("url_placeholder"),
            height=40,
            font=ctk.CTkFont(size=13)
        )
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.url_entry.bind("<Return>", lambda event: self._start_fetch_metadata())

        # ➕ Düyməsi (Yalnız çoxlu rejimdə aktivləşir)
        self.add_url_btn = ctk.CTkButton(
            self.first_input_row,
            text="➕",
            width=42,
            height=40,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2b9348",
            hover_color="#1f6f36",
            command=self._add_url_row
        )

        # Toplu Yapışdır düyməsi (Yalnız çoxlu rejimdə aktivləşir)
        self.batch_paste_btn = ctk.CTkButton(
            self.first_input_row,
            text=self.t("batch_paste_btn"),
            width=115,
            height=40,
            fg_color="#3a86ff",
            hover_color="#2563eb",
            command=self._batch_paste
        )

        # Bütün sətirləri təmizlə düyməsi (Yalnız çoxlu rejimdə aktivləşir)
        self.clear_all_urls_btn = ctk.CTkButton(
            self.first_input_row,
            text=self.t("clear_all_urls_btn"),
            width=80,
            height=40,
            fg_color="#6c757d",
            hover_color="#495057",
            command=self._clear_all_urls
        )

        self.paste_btn = ctk.CTkButton(
            self.first_input_row,
            text=self.t("paste_btn"),
            width=90,
            height=40,
            command=self._paste_clipboard
        )
        self.paste_btn.pack(side="left", padx=(0, 8))

        self.clear_btn = ctk.CTkButton(
            self.first_input_row,
            text=self.t("clear_btn"),
            width=80,
            height=40,
            fg_color="#e63946",
            hover_color="#b02a37",
            command=self._clear_url
        )
        self.clear_btn.pack(side="left", padx=(0, 8))

        self.fetch_btn = ctk.CTkButton(
            self.first_input_row,
            text=self.t("fetch_btn"),
            width=115,
            height=40,
            fg_color="#0077b6",
            hover_color="#023e8a",
            command=self._start_fetch_metadata
        )
        self.fetch_btn.pack(side="left")

        # İlkin sətirlər siyahısı
        self.url_entries = [self.url_entry]

    def _pack_first_row_controls(self):
        """1-ci sətir idarəetmə düymələrinin səliqəli yerləşdirilməsi."""
        self.add_url_btn.pack_forget()
        self.batch_paste_btn.pack_forget()
        self.clear_all_urls_btn.pack_forget()
        self.paste_btn.pack_forget()
        self.clear_btn.pack_forget()
        self.fetch_btn.pack_forget()

        if self.multi_mode_var.get():
            self.add_url_btn.pack(side="left", padx=(0, 6))
            self.batch_paste_btn.pack(side="left", padx=(0, 6))
            self.clear_all_urls_btn.pack(side="left", padx=(0, 6))
            self.url_count_badge.pack(side="left")
        else:
            self.url_count_badge.pack_forget()

        self.paste_btn.pack(side="left", padx=(0, 6))
        self.clear_btn.pack(side="left", padx=(0, 6))
        self.fetch_btn.pack(side="left")

    def _on_multi_mode_toggle(self):
        """Çoxlu yükləmə rejimi aktivləşdirildikdə və ya söndürüldükdə."""
        is_multi = self.multi_mode_var.get()
        self._pack_first_row_controls()

        if is_multi:
            self.filename_hint.configure(text=self.t("multi_hint"))
            self._update_url_count_badge()
        else:
            self.filename_hint.configure(text=self.t("filename_hint"))
            for rf in list(self.url_row_frames):
                rf.destroy()
            self.url_row_frames.clear()
            self.url_entries = [self.url_entry]
            self.add_url_btn.configure(state="normal")

    def _update_url_count_badge(self):
        count = len(self.url_entries)
        self.url_count_badge.configure(text=f"({count}/{self.max_urls})")
        if count >= self.max_urls:
            self.add_url_btn.configure(state="disabled")
        else:
            self.add_url_btn.configure(state="normal")

    def _add_url_row(self, initial_text=""):
        """Yeni bir URL giriş sətri əlavə edir (Maksimum 99 ədəd)."""
        current_count = len(self.url_entries)
        if current_count >= self.max_urls:
            messagebox.showwarning(self.t("warn_title"), self.t("max_urls_reached"))
            return

        idx = current_count + 1

        row_frame = ctk.CTkFrame(self.url_container, fg_color="transparent")
        row_frame.pack(fill="x", pady=(6, 0))

        # Nömrə nişanı
        badge = ctk.CTkLabel(
            row_frame,
            text=f"#{idx}",
            width=28,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="gray"
        )
        badge.pack(side="left", padx=(0, 6))

        # Giriş sahəsi
        entry = ctk.CTkEntry(
            row_frame,
            placeholder_text=f"URL #{idx}: {self.t('url_placeholder')}",
            height=38,
            font=ctk.CTkFont(size=13)
        )
        entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        if initial_text:
            entry.insert(0, initial_text)

        # Yapışdır düyməsi
        paste_btn = ctk.CTkButton(
            row_frame,
            text="📋",
            width=42,
            height=38,
            command=lambda e=entry: self._paste_into_entry(e)
        )
        paste_btn.pack(side="left", padx=(0, 6))

        # Sətiri sil düyməsi
        del_btn = ctk.CTkButton(
            row_frame,
            text="🗑",
            width=42,
            height=38,
            fg_color="#e63946",
            hover_color="#b02a37",
            command=lambda rf=row_frame, ent=entry: self._remove_url_row(rf, ent)
        )
        del_btn.pack(side="left")

        self.url_entries.append(entry)
        self.url_row_frames.append(row_frame)
        self._update_url_count_badge()

    def _remove_url_row(self, row_frame, entry):
        """Əlavə edilmiş URL sətirini silir."""
        row_frame.destroy()
        if entry in self.url_entries:
            self.url_entries.remove(entry)
        if row_frame in self.url_row_frames:
            self.url_row_frames.remove(row_frame)
        self._update_url_count_badge()

    def _clear_all_urls(self):
        """Bütün əlavə edilmiş URL sətirlərini təmizləyir və sıfırlayır."""
        self.url_entry.delete(0, "end")
        for rf in list(self.url_row_frames):
            rf.destroy()
        self.url_row_frames.clear()
        self.url_entries = [self.url_entry]
        self._update_url_count_badge()

    def _batch_paste(self):
        """Panodakı bütün linkləri (sətir-sətir ayrılmış) avtomatik çoxlu sətir kimi əlavə edir."""
        try:
            raw_text = self.clipboard_get()
            if not raw_text:
                return

            lines = [l.strip() for l in raw_text.splitlines() if l.strip()]
            valid_urls = []
            for line in lines:
                for token in line.split():
                    if "http://" in token or "https://" in token or "youtu" in token:
                        valid_urls.append(token)

            if not valid_urls:
                valid_urls = lines

            if not valid_urls:
                return

            added_count = 0
            for url in valid_urls:
                if len(self.url_entries) >= self.max_urls:
                    break

                # İlk boş sətir varsa onu doldur
                filled = False
                for ent in self.url_entries:
                    if not ent.get().strip():
                        ent.insert(0, url)
                        filled = True
                        added_count += 1
                        break

                if not filled and len(self.url_entries) < self.max_urls:
                    self._add_url_row(initial_text=url)
                    added_count += 1

            self._update_url_count_badge()
            self._append_log(f"[INFO] Toplu Yapışdırma: {added_count} link xanalara əlavə edildi.")
        except Exception:
            pass

    def _paste_into_entry(self, entry_widget):
        """Panodakı linki birbaşa hədəf sətirə yapışdırır."""
        try:
            txt = self.clipboard_get().strip()
            entry_widget.delete(0, "end")
            entry_widget.insert(0, txt)
        except Exception:
            pass

    def _create_preview_section(self):
        self.preview_frame = ctk.CTkFrame(self.main_container, corner_radius=12)
        self.preview_frame.pack(fill="x", pady=(0, 12), padx=5)

        preview_inner = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        preview_inner.pack(fill="x", padx=15, pady=12)

        self.thumb_label = ctk.CTkLabel(
            preview_inner,
            text="[ Önizləmə ]",
            width=160,
            height=90,
            corner_radius=8,
            fg_color=("#d0d0d0", "#2b2b2b")
        )
        self.thumb_label.pack(side="left", padx=(0, 15))

        meta_box = ctk.CTkFrame(preview_inner, fg_color="transparent")
        meta_box.pack(side="left", fill="both", expand=True)

        self.video_title_lbl = ctk.CTkLabel(
            meta_box,
            text=self.t("preview_empty"),
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
            wraplength=520,
            justify="left"
        )
        self.video_title_lbl.pack(anchor="w", pady=(0, 4))

        self.video_channel_lbl = ctk.CTkLabel(
            meta_box,
            text=f"{self.t('channel_prefix')}--",
            font=ctk.CTkFont(size=12),
            text_color="gray",
            anchor="w"
        )
        self.video_channel_lbl.pack(anchor="w")

        self.video_duration_lbl = ctk.CTkLabel(
            meta_box,
            text=f"{self.t('duration_prefix')}--:-- | --",
            font=ctk.CTkFont(size=12),
            text_color="gray",
            anchor="w"
        )
        self.video_duration_lbl.pack(anchor="w")

    def _create_filename_section(self):
        name_frame = ctk.CTkFrame(self.main_container, corner_radius=12)
        name_frame.pack(fill="x", pady=(0, 12), padx=5)

        name_inner = ctk.CTkFrame(name_frame, fg_color="transparent")
        name_inner.pack(fill="x", padx=15, pady=12)

        lbl_row = ctk.CTkFrame(name_inner, fg_color="transparent")
        lbl_row.pack(fill="x", pady=(0, 6))

        self.filename_lbl = ctk.CTkLabel(
            lbl_row,
            text=self.t("filename_label"),
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.filename_lbl.pack(side="left")

        self.filename_hint = ctk.CTkLabel(
            lbl_row,
            text=self.t("filename_hint"),
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.filename_hint.pack(side="right")

        row = ctk.CTkFrame(name_inner, fg_color="transparent")
        row.pack(fill="x")

        self.filename_entry = ctk.CTkEntry(
            row,
            textvariable=self.custom_filename_var,
            placeholder_text=self.t("filename_placeholder"),
            font=ctk.CTkFont(size=12),
            height=36
        )
        self.filename_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.reset_filename_btn = ctk.CTkButton(
            row,
            text=self.t("reset_btn"),
            width=110,
            height=36,
            fg_color="#495057",
            hover_color="#343a40",
            command=self._reset_filename_to_original
        )
        self.reset_filename_btn.pack(side="left", padx=(0, 8))

        self.clear_filename_btn = ctk.CTkButton(
            row,
            text=self.t("clear_btn"),
            width=80,
            height=36,
            fg_color="#6c757d",
            hover_color="#495057",
            command=lambda: self.custom_filename_var.set("")
        )
        self.clear_filename_btn.pack(side="left")

    def _create_options_section(self):
        opt_frame = ctk.CTkFrame(self.main_container, corner_radius=12)
        opt_frame.pack(fill="x", pady=(0, 12), padx=5)

        opt_inner = ctk.CTkFrame(opt_frame, fg_color="transparent")
        opt_inner.pack(fill="x", padx=15, pady=12)

        top_row = ctk.CTkFrame(opt_inner, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 10))

        self.mode_lbl = ctk.CTkLabel(top_row, text=self.t("mode_label"), font=ctk.CTkFont(size=13, weight="bold"))
        self.mode_lbl.pack(side="left", padx=(0, 15))

        self.mode_selector = ctk.CTkSegmentedButton(
            top_row,
            values=[self.t("mode_video"), self.t("mode_audio")],
            command=self._on_mode_changed,
            height=32
        )
        self.mode_selector.set(self.t("mode_video"))
        self.mode_selector.pack(side="left")

        # Dinamik seçimlər paneli
        self.dynamic_options_row = ctk.CTkFrame(opt_inner, fg_color="transparent")
        self.dynamic_options_row.pack(fill="x", pady=(0, 10))

        # 1-ci Seçim Qutusu
        self.opt1_label = ctk.CTkLabel(self.dynamic_options_row, text=self.t("video_quality_label"), font=ctk.CTkFont(size=12))
        self.opt1_label.grid(row=0, column=0, sticky="w", padx=(0, 10), pady=4)

        self.opt1_menu = ctk.CTkOptionMenu(
            self.dynamic_options_row,
            values=["Best", "1080p", "720p", "480p", "360p"],
            width=180
        )
        self.opt1_menu.set("Best")
        self.opt1_menu.grid(row=0, column=1, sticky="w", padx=(0, 25), pady=4)

        # 2-ci Seçim Qutusu
        self.opt2_label = ctk.CTkLabel(self.dynamic_options_row, text=self.t("video_format_label"), font=ctk.CTkFont(size=12))
        self.opt2_label.grid(row=0, column=2, sticky="w", padx=(0, 10), pady=4)

        self.opt2_menu = ctk.CTkOptionMenu(
            self.dynamic_options_row,
            values=["MP4", "MKV", "WEBM"],
            width=150
        )
        self.opt2_menu.set("MP4")
        self.opt2_menu.grid(row=0, column=3, sticky="w", pady=4)

        # Əlavə Seçimlər (2x2 səliqəli şəbəkə)
        extra_row = ctk.CTkFrame(opt_inner, fg_color="transparent")
        extra_row.pack(fill="x", pady=(5, 0))

        self.playlist_var = ctk.BooleanVar(value=False)
        self.playlist_checkbox = ctk.CTkCheckBox(
            extra_row,
            text=self.t("playlist_checkbox"),
            variable=self.playlist_var,
            font=ctk.CTkFont(size=12)
        )
        self.playlist_checkbox.grid(row=0, column=0, sticky="w", padx=(0, 24), pady=(0, 6))

        self.subtitles_var = ctk.BooleanVar(value=False)
        self.subtitles_checkbox = ctk.CTkCheckBox(
            extra_row,
            text=self.t("subtitles_checkbox"),
            variable=self.subtitles_var,
            font=ctk.CTkFont(size=12)
        )
        self.subtitles_checkbox.grid(row=0, column=1, sticky="w", pady=(0, 6))

        # Albom şəkli (Cover Art) Seçimi
        self.album_art_checkbox = ctk.CTkCheckBox(
            extra_row,
            text=self.t("album_art_checkbox"),
            variable=self.album_art_var,
            font=ctk.CTkFont(size=12)
        )
        self.album_art_checkbox.grid(row=1, column=0, sticky="w", padx=(0, 24))

        # WhatsApp Uyğunluğu (H.264 + AAC) Seçimi
        self.whatsapp_checkbox = ctk.CTkCheckBox(
            extra_row,
            text=self.t("whatsapp_checkbox"),
            variable=self.whatsapp_compat_var,
            font=ctk.CTkFont(size=12)
        )
        self.whatsapp_checkbox.grid(row=1, column=1, sticky="w")

    def _create_destination_section(self):
        dest_frame = ctk.CTkFrame(self.main_container, corner_radius=12)
        dest_frame.pack(fill="x", pady=(0, 12), padx=5)

        dest_inner = ctk.CTkFrame(dest_frame, fg_color="transparent")
        dest_inner.pack(fill="x", padx=15, pady=12)

        self.dest_lbl = ctk.CTkLabel(dest_inner, text=self.t("dest_label"), font=ctk.CTkFont(size=13, weight="bold"))
        self.dest_lbl.pack(anchor="w", pady=(0, 6))

        row = ctk.CTkFrame(dest_inner, fg_color="transparent")
        row.pack(fill="x")

        self.dest_entry = ctk.CTkEntry(
            row,
            textvariable=self.output_dir_var,
            font=ctk.CTkFont(size=12),
            height=36
        )
        self.dest_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.browse_btn = ctk.CTkButton(
            row,
            text=self.t("browse_btn"),
            width=110,
            height=36,
            command=self._browse_directory
        )
        self.browse_btn.pack(side="left", padx=(0, 8))

        self.open_dir_btn = ctk.CTkButton(
            row,
            text=self.t("open_dir_btn"),
            width=110,
            height=36,
            fg_color="#4a4e69",
            hover_color="#22223b",
            command=self._open_current_directory
        )
        self.open_dir_btn.pack(side="left")

    def _create_progress_section(self):
        self.prog_frame = ctk.CTkFrame(self.main_container, corner_radius=12)
        self.prog_frame.pack(fill="x", pady=(0, 12), padx=5)

        prog_inner = ctk.CTkFrame(self.prog_frame, fg_color="transparent")
        prog_inner.pack(fill="x", padx=15, pady=12)

        status_row = ctk.CTkFrame(prog_inner, fg_color="transparent")
        status_row.pack(fill="x", pady=(0, 6))

        self.status_lbl = ctk.CTkLabel(
            status_row,
            text=self.t("status_ready"),
            font=ctk.CTkFont(size=13),
            anchor="w"
        )
        self.status_lbl.pack(side="left", fill="x", expand=True)

        self.percent_lbl = ctk.CTkLabel(
            status_row,
            text="0%",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("#1f538d", "#3a86ff")
        )
        self.percent_lbl.pack(side="right")

        self.progress_bar = ctk.CTkProgressBar(prog_inner, height=14, corner_radius=7)
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", pady=(0, 6))

        stats_row = ctk.CTkFrame(prog_inner, fg_color="transparent")
        stats_row.pack(fill="x")

        self.size_lbl = ctk.CTkLabel(stats_row, text=f"{self.t('size_label')}-- / --", font=ctk.CTkFont(size=11), text_color="gray")
        self.size_lbl.pack(side="left", padx=(0, 20))

        self.speed_lbl = ctk.CTkLabel(stats_row, text=f"{self.t('speed_label')}-- MB/s", font=ctk.CTkFont(size=11), text_color="gray")
        self.speed_lbl.pack(side="left", padx=(0, 20))

        self.eta_lbl = ctk.CTkLabel(stats_row, text=f"{self.t('eta_label')}--:--", font=ctk.CTkFont(size=11), text_color="gray")
        self.eta_lbl.pack(side="left")

    def _create_action_buttons(self):
        btn_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 12), padx=5)

        self.download_btn = ctk.CTkButton(
            btn_frame,
            text=self.t("download_btn"),
            font=ctk.CTkFont(size=15, weight="bold"),
            height=46,
            fg_color="#0077b6",
            hover_color="#023e8a",
            command=self._start_download
        )
        self.download_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.cancel_btn = ctk.CTkButton(
            btn_frame,
            text=self.t("cancel_btn"),
            font=ctk.CTkFont(size=14, weight="bold"),
            height=46,
            width=140,
            fg_color="#d90429",
            hover_color="#9a031e",
            state="disabled",
            command=self._cancel_download
        )
        self.cancel_btn.pack(side="left")

    def _create_log_section(self):
        log_frame = ctk.CTkFrame(self.main_container, corner_radius=12)
        log_frame.pack(fill="both", expand=True, pady=(0, 5), padx=5)

        log_inner = ctk.CTkFrame(log_frame, fg_color="transparent")
        log_inner.pack(fill="both", expand=True, padx=15, pady=12)

        header_row = ctk.CTkFrame(log_inner, fg_color="transparent")
        header_row.pack(fill="x", pady=(0, 6))

        self.log_header_lbl = ctk.CTkLabel(header_row, text=self.t("log_header"), font=ctk.CTkFont(size=12, weight="bold"))
        self.log_header_lbl.pack(side="left")

        self.ffmpeg_badge = ctk.CTkLabel(
            header_row,
            text="FFmpeg...",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.ffmpeg_badge.pack(side="right")

        self.log_box = ctk.CTkTextbox(log_inner, height=110, font=ctk.CTkFont(family="Consolas", size=11))
        self.log_box.pack(fill="both", expand=True)
        self.log_box.insert("end", "[System] YouDow initialized.\n")

    # -------------------------------------------------------------------------
    # Dil Dəyişməsi və Yenilənməsi (Dynamic Language Switch)
    # -------------------------------------------------------------------------
    def _on_language_changed(self, lang_name):
        code_map = {"Azərbaycan": "az", "English": "en", "Türkçe": "tr"}
        code = code_map.get(lang_name, "az")
        self._apply_language(code)

    def _apply_language(self, lang_code):
        self.current_lang = lang_code
        t = LANGUAGES.get(lang_code, LANGUAGES["az"])

        # Başlıq və üst idarəetmələr
        self.app_subtitle.configure(text=t["subtitle"])
        self.lang_label.configure(text=t["lang_label"])
        self.theme_label.configure(text=t["theme_label"])

        # URL bölməsi
        self.url_lbl.configure(text=t["url_label"])
        self.multi_mode_switch.configure(text=t["multi_mode_switch"])
        self.url_entry.configure(placeholder_text=t["url_placeholder"])
        self.batch_paste_btn.configure(text=t["batch_paste_btn"])
        self.clear_all_urls_btn.configure(text=t["clear_all_urls_btn"])
        self.paste_btn.configure(text=t["paste_btn"])
        self.clear_btn.configure(text=t["clear_btn"])
        self.fetch_btn.configure(text=t["fetch_btn"])

        # Önizləmə
        if not self.current_video_info:
            self.video_title_lbl.configure(text=t["preview_empty"])
            self.video_channel_lbl.configure(text=f"{t['channel_prefix']}--")
            self.video_duration_lbl.configure(text=f"{t['duration_prefix']}--:-- | --")
            self.status_lbl.configure(text=t["status_ready"])

        # Fayl adı
        self.filename_lbl.configure(text=t["filename_label"])
        if self.multi_mode_var.get():
            self.filename_hint.configure(text=t["multi_hint"])
        else:
            self.filename_hint.configure(text=t["filename_hint"])
        self.filename_entry.configure(placeholder_text=t["filename_placeholder"])
        self.reset_filename_btn.configure(text=t["reset_btn"])
        self.clear_filename_btn.configure(text=t["clear_btn"])

        # Rejim və seçimlər
        current_mode = self.mode_selector.get()
        is_video_mode = "Video" in current_mode or "Video" in self.t("mode_video")

        self.mode_lbl.configure(text=t["mode_label"])
        self.mode_selector.configure(values=[t["mode_video"], t["mode_audio"]])
        self.mode_selector.set(t["mode_video"] if is_video_mode else t["mode_audio"])
        self._on_mode_changed(self.mode_selector.get())

        self.playlist_checkbox.configure(text=t["playlist_checkbox"])
        self.subtitles_checkbox.configure(text=t["subtitles_checkbox"])
        self.album_art_checkbox.configure(text=t["album_art_checkbox"])
        self.whatsapp_checkbox.configure(text=t["whatsapp_checkbox"])

        # Qovluq bölməsi
        self.dest_lbl.configure(text=t["dest_label"])
        self.browse_btn.configure(text=t["browse_btn"])
        self.open_dir_btn.configure(text=t["open_dir_btn"])

        # Düymələr və Log
        self.download_btn.configure(text=t["download_btn"])
        self.cancel_btn.configure(text=t["cancel_btn"])
        self.log_header_lbl.configure(text=t["log_header"])

        # Statistikalar
        self.size_lbl.configure(text=f"{t['size_label']}-- / --")
        self.speed_lbl.configure(text=f"{t['speed_label']}-- MB/s")
        self.eta_lbl.configure(text=f"{t['eta_label']}--:--")

        self._check_ffmpeg_status()

    # -------------------------------------------------------------------------
    # UI Hadisələri və Məntiq (Event Handlers)
    # -------------------------------------------------------------------------
    def _change_theme(self, choice):
        if "Dark" in choice or "Qaranlıq" in choice or "Karanlık" in choice:
            ctk.set_appearance_mode("dark")
        elif "Light" in choice or "İşıqlı" in choice or "Aydınlık" in choice:
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("system")

    def _on_mode_changed(self, mode):
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        if mode == t["mode_video"] or "Video" in mode:
            self.opt1_label.configure(text=t["video_quality_label"])
            self.opt1_menu.configure(values=[f"{t['quality_best']}", "1080p (Full HD)", "720p (HD)", "480p", "360p"])
            self.opt1_menu.set(f"{t['quality_best']}")

            self.opt2_label.configure(text=t["video_format_label"])
            self.opt2_menu.configure(values=["MP4", "MKV", "WEBM"])
            self.opt2_menu.set("MP4")
        else:
            self.opt1_label.configure(text=t["audio_format_label"])
            self.opt1_menu.configure(values=["MP3", "M4A", "WAV", "FLAC"])
            self.opt1_menu.set("MP3")

            self.opt2_label.configure(text=t["audio_bitrate_label"])
            self.opt2_menu.configure(values=[t["bitrate_320"], t["bitrate_256"], t["bitrate_192"], t["bitrate_128"]])
            self.opt2_menu.set(t["bitrate_320"])

    def _paste_clipboard(self):
        try:
            clipboard_text = self.clipboard_get().strip()
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, clipboard_text)
            self._start_fetch_metadata()
        except Exception:
            pass

    def _clear_url(self):
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        self.url_entry.delete(0, "end")
        self.custom_filename_var.set("")
        self.original_video_title = ""
        self.video_title_lbl.configure(text=t["preview_empty"])
        self.video_channel_lbl.configure(text=f"{t['channel_prefix']}--")
        self.video_duration_lbl.configure(text=f"{t['duration_prefix']}--:-- | --")
        self.thumb_label.configure(text="[ Preview ]", image="")
        self.progress_bar.set(0)
        self.percent_lbl.configure(text="0%")
        self.current_video_info = None

    def _reset_filename_to_original(self):
        if self.original_video_title:
            self.custom_filename_var.set(sanitize_filename(self.original_video_title))

    def _browse_directory(self):
        selected_dir = filedialog.askdirectory(initialdir=self.output_dir_var.get())
        if selected_dir:
            self.output_dir_var.set(os.path.normpath(selected_dir))

    def _open_current_directory(self):
        path = self.output_dir_var.get()
        if os.path.exists(path):
            os.startfile(path)
        else:
            messagebox.showwarning(self.t("warn_title"), self.t("warn_no_dir"))

    def _append_log(self, text):
        def _insert():
            self.log_box.insert("end", text.strip() + "\n")
            self.log_box.see("end")
        self.after(0, _insert)

    def _check_ffmpeg_status(self):
        ffmpeg_bin = get_ffmpeg_path()
        if ffmpeg_bin:
            self.ffmpeg_badge.configure(text=self.t("ffmpeg_active"), text_color="#2b9348")
        else:
            self.ffmpeg_badge.configure(text=self.t("ffmpeg_missing"), text_color="#e63946")

    # -------------------------------------------------------------------------
    # Video Məlumatlarını Gətirmək (Fetch Metadata)
    # -------------------------------------------------------------------------
    def _start_fetch_metadata(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning(self.t("warn_title"), self.t("warn_enter_url"))
            return

        if self.fetch_thread and self.fetch_thread.is_alive():
            return

        self.fetch_btn.configure(state="disabled")
        self.video_title_lbl.configure(text=self.t("preview_loading"))
        self.status_lbl.configure(text=self.t("status_fetching"))

        self.fetch_thread = threading.Thread(target=self._fetch_metadata_worker, args=(url,), daemon=True)
        self.fetch_thread.start()

    def _fetch_metadata_worker(self, url):
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': 'in_playlist',
                'skip_download': True
            }

            ffmpeg_bin = get_ffmpeg_path()
            if ffmpeg_bin:
                ydl_opts['ffmpeg_location'] = ffmpeg_bin

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                self.current_video_info = info
                self.after(0, self._update_preview_ui, info)
        except Exception as e:
            err_msg = str(e)
            self.after(0, self._on_fetch_error, err_msg)

    def _update_preview_ui(self, info):
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        self.fetch_btn.configure(state="normal")
        self.status_lbl.configure(text=t["status_fetched"])

        is_playlist = 'entries' in info and info['entries'] is not None

        if is_playlist:
            title = info.get('title', 'YouTube Playlist')
            count = len(list(info.get('entries', [])))
            channel = info.get('uploader', info.get('channel', 'Various'))
            self.original_video_title = title
            self.video_title_lbl.configure(text=f"📋 {t['type_playlist']}: {title}")
            self.video_channel_lbl.configure(text=f"{t['channel_prefix']}{channel}")
            self.video_duration_lbl.configure(text=f"{t['video_count_prefix']}{count} | {t['type_playlist']}")
            self.thumb_label.configure(text=f"[ {t['type_playlist']} ]", image="")
            self._append_log(f"[INFO] Playlist: '{title}' ({count})")
        else:
            title = info.get('title', 'Unknown Title')
            channel = info.get('uploader', info.get('channel', 'Unknown'))
            duration = format_seconds(info.get('duration', 0))
            views = info.get('view_count', 0)
            views_str = f"{views:,}" if views else "--"

            self.original_video_title = title
            if not self.custom_filename_var.get().strip():
                self.custom_filename_var.set(sanitize_filename(title))

            self.video_title_lbl.configure(text=title)
            self.video_channel_lbl.configure(text=f"{t['channel_prefix']}{channel}{t['views_prefix']}{views_str}")
            self.video_duration_lbl.configure(text=f"{t['duration_prefix']}{duration} | {t['type_single']}")
            self._append_log(f"[INFO] Video: '{title}' ({duration})")

            thumb_url = info.get('thumbnail')
            if thumb_url:
                threading.Thread(target=self._load_thumbnail, args=(thumb_url,), daemon=True).start()

    def _load_thumbnail(self, url):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=8) as response:
                image_data = response.read()
            pil_img = Image.open(BytesIO(image_data))
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(160, 90))

            def _set_img():
                self.thumb_label.configure(image=ctk_img, text="")
            self.after(0, _set_img)
        except Exception:
            pass

    def _on_fetch_error(self, err_msg):
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        self.fetch_btn.configure(state="normal")
        self.video_title_lbl.configure(text=t["preview_error"])
        self.status_lbl.configure(text=t["status_error"])
        self._append_log(f"[ERROR] {err_msg}")
        messagebox.showerror(t["error_title"], f"{t['preview_error']}\n\n{err_msg}")

    # -------------------------------------------------------------------------
    # Yükləmə Əməliyyatları (Download Worker & Hook)
    # -------------------------------------------------------------------------
    def _start_download(self):
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])

        # Bütün daxil edilmiş (boş olmayan) linkləri toplayırıq
        urls = [e.get().strip() for e in self.url_entries if e.get().strip()]

        if not urls:
            messagebox.showwarning(t["warn_title"], t["warn_enter_url"])
            return

        # Maksimum 99 link limiti təminatı
        if len(urls) > self.max_urls:
            urls = urls[:self.max_urls]

        dest_folder = self.output_dir_var.get().strip()
        if not os.path.exists(dest_folder):
            try:
                os.makedirs(dest_folder, exist_ok=True)
            except Exception as e:
                messagebox.showerror(t["error_title"], f"{t['warn_no_dir']}\n{e}")
                return

        if self.is_downloading:
            return

        self.is_downloading = True
        self.cancel_requested = False
        self.download_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self.progress_bar.set(0)
        self.percent_lbl.configure(text="0%")
        self.status_lbl.configure(text=t["status_preparing"])

        mode = self.mode_selector.get()
        opt1 = self.opt1_menu.get()
        opt2 = self.opt2_menu.get()
        allow_playlist = self.playlist_var.get()
        get_subtitles = self.subtitles_var.get()
        custom_filename = self.custom_filename_var.get().strip()

        # Əgər tək linkdirsə, adi yükləmə; çoxlu linkdirsə, multi-worker işə düşür
        if len(urls) == 1:
            self.current_download_index = 1
            self.total_download_count = 1
            self.download_thread = threading.Thread(
                target=self._download_worker,
                args=(urls[0], dest_folder, mode, opt1, opt2, allow_playlist, get_subtitles, custom_filename),
                daemon=True
            )
        else:
            self.total_download_count = len(urls)
            self.download_thread = threading.Thread(
                target=self._multi_download_worker,
                args=(urls, dest_folder, mode, opt1, opt2, allow_playlist, get_subtitles),
                daemon=True
            )

        self.download_thread.start()

    def _cancel_download(self):
        if self.is_downloading:
            self.cancel_requested = True
            self.status_lbl.configure(text=self.t("status_cancelled"))
            self.cancel_btn.configure(state="disabled")
            self._append_log("[SYSTEM] Cancel requested by user.")

    def _progress_hook(self, d):
        if self.cancel_requested:
            raise Exception("DOWNLOAD_CANCELLED_BY_USER")

        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        status = d.get('status')
        if status == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
            downloaded = d.get('downloaded_bytes', 0)
            speed = d.get('speed', 0)
            eta = d.get('eta', 0)
            filename = os.path.basename(d.get('filename', 'File'))

            percent = 0.0
            if total > 0:
                percent = downloaded / total
                percent_str = f"{int(percent * 100)}%"
            else:
                percent_str = "--%"

            speed_str = f"{format_bytes(speed)}/s" if speed else "-- MB/s"
            size_str = f"{t['size_label']}{format_bytes(downloaded)} / {format_bytes(total)}"
            eta_str = f"{t['eta_label']}{format_seconds(eta)}"

            # Multi rejimdə prefiks: [1/15]
            if self.total_download_count > 1:
                status_prefix = f"[{self.current_download_index}/{self.total_download_count}] "
            else:
                status_prefix = ""

            def _update():
                self.progress_bar.set(percent)
                self.percent_lbl.configure(text=percent_str)
                self.status_lbl.configure(text=f"{status_prefix}{t['status_downloading']}{filename}")
                self.size_lbl.configure(text=size_str)
                self.speed_lbl.configure(text=f"{t['speed_label']}{speed_str}")
                self.eta_lbl.configure(text=eta_str)

            self.after(0, _update)

        elif status == 'finished':
            def _finished_download():
                self.progress_bar.set(1.0)
                self.percent_lbl.configure(text="100%")
                self.status_lbl.configure(text=t["status_converting"])
                self._append_log("[INFO] Download completed, processing...")
            self.after(0, _finished_download)

    def _build_ydl_opts(self, dest_folder, mode, opt1, opt2, allow_playlist, get_subtitles, filename_template):
        """yt-dlp parametrlərini hazırlayan köməkçi metod."""
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        ffmpeg_bin = get_ffmpeg_path()
        is_audio = mode == t["mode_audio"] or "Audio" in mode or "Ses" in mode

        if allow_playlist:
            outtmpl = os.path.join(dest_folder, "%(playlist_title&{}/|)s" + f"{filename_template}.%(ext)s")
        else:
            outtmpl = os.path.join(dest_folder, f"{filename_template}.%(ext)s")

        ydl_opts = {
            'outtmpl': outtmpl,
            'progress_hooks': [self._progress_hook],
            'logger': YTDLPLogger(self._append_log),
            'noplaylist': not allow_playlist,
            'ignoreerrors': True,
        }

        if ffmpeg_bin:
            ydl_opts['ffmpeg_location'] = ffmpeg_bin

        if get_subtitles:
            ydl_opts['writesubtitles'] = True
            ydl_opts['writeautomaticsub'] = True
            ydl_opts['subtitlesformat'] = 'srt/best'

        if is_audio:
            audio_format = opt1.lower()
            bitrate_match = re.search(r'\d+', opt2)
            bitrate = bitrate_match.group(0) if bitrate_match else "192"

            ydl_opts['format'] = 'bestaudio/best'

            postprocessors = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': audio_format,
                'preferredquality': bitrate,
            }]

            # Albom şəkli (Cover Art / Thumbnail) və ID3 Metadata inteqrasiyası
            if self.album_art_var.get() and ffmpeg_bin:
                ydl_opts['writethumbnail'] = True
                postprocessors.extend([
                    {
                        'key': 'FFmpegThumbnailsConvertor',
                        'format': 'jpg',
                    },
                    {
                        'key': 'FFmpegMetadata',
                        'add_metadata': True,
                    },
                    {
                        'key': 'EmbedThumbnail',
                        'already_have_thumbnail': False,
                    },
                ])
                self._append_log("[PARAMETR] Albom şəkli (Cover Art) və ID3 meta məlumatları aktivdir [✔]")

            ydl_opts['postprocessors'] = postprocessors

        else:
            video_format = opt2.lower()
            res_limit = None
            if "1080p" in opt1:
                res_limit = 1080
            elif "720p" in opt1:
                res_limit = 720
            elif "480p" in opt1:
                res_limit = 480
            elif "360p" in opt1:
                res_limit = 360

            use_wa_compat = self.whatsapp_compat_var.get() and video_format == "mp4"

            if use_wa_compat:
                # WhatsApp yalnız MP4 daxilində H.264 (avc1) + AAC (mp4a) qəbul edir.
                # Əvvəlcə YouTube-un hazır H.264 + AAC axınlarını seçirik (çox sürətli),
                # tapılmazsa əsas axını endirib post-processor ilə uyğunlaşdırırıq.
                if res_limit:
                    ydl_opts['format'] = (
                        f'bestvideo[height<={res_limit}][vcodec^=avc1]+bestaudio[acodec^=mp4a]/'
                        f'best[height<={res_limit}][vcodec^=avc1][acodec^=mp4a]/'
                        f'bestvideo[height<={res_limit}]+bestaudio/best[height<={res_limit}]/best'
                    )
                else:
                    ydl_opts['format'] = (
                        'bestvideo[vcodec^=avc1]+bestaudio[acodec^=mp4a]/'
                        'best[vcodec^=avc1][acodec^=mp4a]/'
                        'bestvideo+bestaudio/best'
                    )
                ydl_opts['postprocessor_args'] = {'merger': ['-movflags', '+faststart']}
            else:
                if res_limit:
                    ydl_opts['format'] = f'bestvideo[height<={res_limit}]+bestaudio/best[height<={res_limit}]/best'
                else:
                    ydl_opts['format'] = 'bestvideo+bestaudio/best'

            ydl_opts['merge_output_format'] = video_format

        return ydl_opts

    def _run_ydl_download(self, url, ydl_opts, mode, opt2):
        """yt-dlp yükləməsini icra edir və lazım olduqda WhatsApp post-processor-unu qoşur."""
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        is_audio = mode == t["mode_audio"] or "Audio" in mode or "Ses" in mode
        use_wa_compat = (not is_audio) and self.whatsapp_compat_var.get() and opt2.lower() == "mp4"
        ffmpeg_bin = get_ffmpeg_path()

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            if use_wa_compat and ffmpeg_bin:
                ydl.add_post_processor(
                    WhatsAppCompatPostProcessor(ffmpeg_bin, get_ffprobe_path(), self._append_log),
                    when='post_process'
                )
            ydl.download([url])

    def _download_worker(self, url, dest_folder, mode, opt1, opt2, allow_playlist, get_subtitles, custom_filename):
        """Tək video yükləmə axını."""
        try:
            clean_custom_name = sanitize_filename(custom_filename)
            filename_template = clean_custom_name if clean_custom_name else "%(title)s"

            ydl_opts = self._build_ydl_opts(
                dest_folder, mode, opt1, opt2, allow_playlist, get_subtitles, filename_template
            )

            self._append_log(f"[STARTED] Dest: {dest_folder}")
            self._append_log(f"[STARTED] URL: {url}")

            self._run_ydl_download(url, ydl_opts, mode, opt2)

            self.after(0, self._on_download_complete, None)

        except Exception as e:
            err_msg = str(e)
            if "DOWNLOAD_CANCELLED_BY_USER" in err_msg:
                self.after(0, self._on_download_cancelled)
            else:
                self.after(0, self._on_download_complete, err_msg)

    def _multi_download_worker(self, urls, dest_folder, mode, opt1, opt2, allow_playlist, get_subtitles):
        """Çoxlu video yükləmə axını (Maksimum 99 video)."""
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        success_count = 0
        total = len(urls)

        self._append_log(f"\n{'='*55}\n[MULTI-START] Çoxlu yükləmə başlandı: Cəmi {total} link\n{'='*55}")

        for idx, url in enumerate(urls, 1):
            if self.cancel_requested:
                break

            self.current_download_index = idx

            def _set_batch_header(i=idx, tot=total, u=url):
                self.status_lbl.configure(text=f"[{i}/{tot}] {t['status_preparing']}")
                self.progress_bar.set(0)
                self.percent_lbl.configure(text="0%")
                self.video_title_lbl.configure(text=f"[{i}/{tot}] {u}")
                self._append_log(f"\n---> [{i}/{tot}] Növbəti link işlənir: {u}")

            self.after(0, _set_batch_header)

            try:
                # Çoxlu rejimdə hər fayl öz orijinal adı ilə saxlanılır
                ydl_opts = self._build_ydl_opts(
                    dest_folder, mode, opt1, opt2, allow_playlist, get_subtitles, "%(title)s"
                )

                self._run_ydl_download(url, ydl_opts, mode, opt2)

                success_count += 1
                self._append_log(f"[✔ UĞURLU] [{idx}/{total}] Link tamamlandı: {url}")

            except Exception as e:
                err_msg = str(e)
                if "DOWNLOAD_CANCELLED_BY_USER" in err_msg:
                    self._append_log(f"[!] Çoxlu yükləmə istifadəçi tərəfindən dayandırıldı.")
                    self.after(0, self._on_download_cancelled)
                    return
                else:
                    self._append_log(f"[XƏTA] [{idx}/{total}] Yüklənmədi: {url} -> {err_msg}")

        # Bütün siyahı bitdikdə
        if not self.cancel_requested:
            self.after(0, self._on_multi_download_complete, success_count, total)

    def _on_download_complete(self, error=None):
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        self.is_downloading = False
        self.download_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")

        if error:
            self.status_lbl.configure(text=t["status_error"])
            self._append_log(f"[ERROR] {error}")
            messagebox.showerror(t["error_title"], f"{t['status_error']}\n\n{error}")
        else:
            self.progress_bar.set(1.0)
            self.percent_lbl.configure(text="100%")
            self.status_lbl.configure(text=t["status_done"])
            self._append_log("[SUCCESS] Download finished!")

            resp = messagebox.askyesno(
                t["complete_title"],
                t["complete_msg"]
            )
            if resp:
                self._open_current_directory()

    def _on_multi_download_complete(self, success_count, total_count):
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        self.is_downloading = False
        self.download_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.progress_bar.set(1.0)
        self.percent_lbl.configure(text="100%")

        status_text = t["batch_done_status"].format(success=success_count, total=total_count)
        self.status_lbl.configure(text=status_text)
        self._append_log(f"\n{'='*55}\n{status_text}\n{'='*55}")

        msg = t["batch_complete_msg"].format(success=success_count, total=total_count)
        resp = messagebox.askyesno(t["complete_title"], msg)
        if resp:
            self._open_current_directory()

    def _on_download_cancelled(self):
        t = LANGUAGES.get(self.current_lang, LANGUAGES["az"])
        self.is_downloading = False
        self.download_btn.configure(state="normal")
        self.cancel_btn.configure(state="disabled")
        self.progress_bar.set(0)
        self.percent_lbl.configure(text="0%")
        self.status_lbl.configure(text=t["status_cancelled"])
        self._append_log("[CANCELLED] Download stopped by user.")
        messagebox.showinfo(t["cancel_info_title"], t["cancel_info_msg"])


# =============================================================================
# Proqramın Giriş Nöqtəsi (Entry Point)
# =============================================================================
if __name__ == "__main__":
    app = YouDowApp()
    app.mainloop()
