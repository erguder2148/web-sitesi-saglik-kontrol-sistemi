"""Kırık Bağlantı Kontrol Aracı - Streamlit arayüzü."""

import pandas as pd
import requests
import streamlit as st

from link_checker import scan_page


st.set_page_config(page_title="Kırık Bağlantı Kontrolü", page_icon="🔗", layout="wide")

st.title("🔗 Kırık Bağlantı Kontrol Aracı")
st.write(
    "Bir web sayfasındaki bağlantıları tarar; çalışan, şüpheli ve hatalı "
    "bağlantıları raporlar."
)

with st.form("scan_form"):
    page_url = st.text_input(
        "Kontrol edilecek sayfa",
        placeholder="https://www.universite.edu.tr",
    )
    timeout = st.slider("Bağlantı başına zaman aşımı (saniye)", 3, 20, 8)
    submitted = st.form_submit_button("Bağlantıları tara", type="primary")

if submitted:
    try:
        with st.spinner("Sayfadaki bağlantılar kontrol ediliyor..."):
            results = scan_page(page_url, timeout)

        if not results:
            st.info("Bu sayfada kontrol edilebilecek bağlantı bulunamadı.")
        else:
            rows = [result.to_dict() for result in results]
            dataframe = pd.DataFrame(rows)

            total = len(dataframe)
            working = int((dataframe["status"] == "Çalışıyor").sum())
            suspicious = total - working

            first, second, third = st.columns(3)
            first.metric("Toplam bağlantı", total)
            second.metric("Çalışan", working)
            third.metric("İncelenecek", suspicious)

            status_filter = st.multiselect(
                "Duruma göre filtrele",
                options=sorted(dataframe["status"].unique()),
                default=sorted(dataframe["status"].unique()),
            )
            filtered = dataframe[dataframe["status"].isin(status_filter)]

            display_columns = {
                "link_text": "Bağlantı metni",
                "url": "Adres",
                "status_code": "HTTP kodu",
                "status": "Durum",
                "response_time_ms": "Yanıt süresi (ms)",
                "error": "Hata",
            }
            st.dataframe(
                filtered[list(display_columns)].rename(columns=display_columns),
                use_container_width=True,
                hide_index=True,
            )

            csv_data = dataframe.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "CSV raporunu indir",
                data=csv_data,
                file_name="baglanti_kontrol_raporu.csv",
                mime="text/csv",
            )

    except ValueError as error:
        st.warning(str(error))
    except requests.RequestException as error:
        st.error(f"Ana sayfaya erişilemedi: {error}")
