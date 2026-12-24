# -*- coding: utf-8 -*-
"""Ana uygulama yönlendiricisi (core/ ve pages/ dosyalarına dokunulmaz)."""
import streamlit as st

from ekstra.tema import tema_uygula

pg = st.navigation(
    {
        "": [
            st.Page("ekstra/ana_sayfa.py", title="Ana Sayfa", icon="🏠", url_path="ana_sayfa", default=True),
        ],
        "Proje Yönetimi": [
            st.Page("pages/1_Maliyet.py", title="Maliyet", icon="💰"),
            st.Page("pages/2_Sure.py", title="Yapım Süresi", icon="📅"),
        ],
        "Yapı ve Deprem": [
            st.Page("pages/3_Kiris_Sehim.py", title="Kiriş Sehimi", icon="📐"),
            st.Page("pages/4_Bina_Hasar.py", title="Bina Hasarı", icon="🏚️"),
        ],
        "Zemin, Malzeme ve Enerji": [
            st.Page("pages/5_Sivilasma.py", title="Sıvılaşma Riski", icon="🌊"),
            st.Page("pages/7_Beton.py", title="Beton Dayanımı", icon="🧱"),
            st.Page("pages/6_Enerji.py", title="Enerji (Örnek)", icon="⚡"),
        ],
        "Analiz ve Doğrulama": [
            st.Page("ekstra/yontem_sonuclar.py", title="Yöntem ve Sonuçlar", icon="📊", url_path="yontem_sonuclar"),
            st.Page("ekstra/duyarlilik.py", title="Duyarlılık Analizi", icon="📈", url_path="duyarlilik"),
            st.Page("ekstra/genelleme.py", title="Genelleme Denetimi", icon="🛡️", url_path="genelleme"),
            st.Page("ekstra/hakkinda.py", title="Hakkında", icon="ℹ️", url_path="hakkinda"),
        ],
    },
    expanded=True,
)

# pg.run() öncesinde görsel komut çağrılmaz (pages/*.py içindeki set_page_config ilk komut olur).
pg.run()
tema_uygula()
