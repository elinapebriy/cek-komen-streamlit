import requests
from bs4 import BeautifulSoup
import streamlit as st
import pandas as pd

# Fungsi cek apakah link bisa dikomentari
def cek_bisa_komentar(url):
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code != 200:
            return False
        soup = BeautifulSoup(r.text, "html.parser")

        if soup.find("textarea", {"name": "comment"}) \
           or soup.find("form", {"id": "commentform"}) \
           or "Leave a Reply" in r.text \
           or "Add Comment" in r.text \
           or "Komentar" in r.text:
            return True
        return False
    except:
        return False

# --- STREAMLIT APP ---
st.title("🔎 Cek Link Bisa Dikomentari")
st.write("Tempelkan daftar link (1 link per baris) di bawah ini:")

link_input = st.text_area("Masukkan link di sini...", height=200)

if st.button("Mulai Proses"):
    daftar_link = [line.strip() for line in link_input.splitlines() if line.strip()]

    if not daftar_link:
        st.error("⚠️ Tidak ada link yang dimasukkan.")
    else:
        total = len(daftar_link)
        st.write(f"Total link: **{total}**")

        hasil_placeholder = st.empty()
        progress_bar = st.progress(0)
        progress_text = st.empty()

        hasil_tabel = []

        for i, link in enumerate(daftar_link, start=1):
            status = "Yes" if cek_bisa_komentar(link) else "No"
            hasil_tabel.append([i, link, status])

            # Update progress
            progress = int((i / total) * 100)
            progress_bar.progress(progress)
            progress_text.text(f"Proses: {i}/{total} link ({progress}%)")

            # Update tabel realtime
            df_temp = pd.DataFrame(hasil_tabel, columns=["No", "URL", "Comment Allowed"])
            hasil_placeholder.table(df_temp)

        # Urutkan hasil: yang bisa dikomentari di atas
        df_hasil = pd.DataFrame(hasil_tabel, columns=["No", "URL", "Comment Allowed"])
        df_sorted = df_hasil.sort_values(by="Comment Allowed", ascending=False)

        st.success("Proses selesai! Semua link sudah dicek ✅")
        st.subheader("📊 Hasil Akhir (Diurutkan)")
        st.table(df_sorted)

        # Ambil hanya URL yang bisa dikomentari
        urls_allowed = df_sorted[df_sorted["Comment Allowed"] == "Yes"]["URL"].tolist()
        urls_text = "\n".join(urls_allowed)

        if urls_allowed:
            st.subheader("📋 Copy URL Bisa Komentar (One Click)")
            st.text_area("Daftar URL yang bisa dikomentari:", urls_text, height=200)
        else:
            st.info("Tidak ada URL yang bisa dikomentari.")

        # Tombol download CSV
        csv = df_sorted.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="💾 Download Hasil CSV",
            data=csv,
            file_name="hasil_cek_komentar_sorted.csv",
            mime="text/csv",
        )
