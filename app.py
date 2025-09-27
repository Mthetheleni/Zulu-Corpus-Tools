import streamlit as st
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from collections import Counter
import docx
import PyPDF2
import chardet

def read_text_file(uploaded_file):
    raw_data = uploaded_file.read()
    result = chardet.detect(raw_data)
    encoding = result['encoding'] or 'utf-8'
    return raw_data.decode(encoding, errors='ignore')

def read_docx_file(uploaded_file):
    doc = docx.Document(uploaded_file)
    return "\n".join([para.text for para in doc.paragraphs])

def read_pdf_file(uploaded_file):
    text = ""
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    for page in pdf_reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

def read_file(uploaded_file):
    if uploaded_file.name.endswith(".txt"):
        return read_text_file(uploaded_file)
    elif uploaded_file.name.endswith(".docx"):
        return read_docx_file(uploaded_file)
    elif uploaded_file.name.endswith(".pdf"):
        return read_pdf_file(uploaded_file)
    else:
        return None

def get_concordance(text, word, width=5):
    words = text.split()
    concordance_list = []
    for i, w in enumerate(words):
        if w.lower() == word.lower():
            left_context = " ".join(words[max(0, i-width):i])
            right_context = " ".join(words[i+1:i+1+width])
            concordance_list.append(f"{left_context} {w} {right_context}")
    return concordance_list

def main():
    st.set_page_config(page_title="Mthuli Buthelezi - Corpus Tool", layout="wide")
    st.title("📖 Uhlelo LokuHlaziya iKhophasi yesiZulu")

    uploaded_file = st.file_uploader(
        "⬆️ Layisha isigudlo (TXT, DOCX, PDF)", 
        type=["txt", "docx", "pdf"]
    )

    if uploaded_file:
        text = read_file(uploaded_file)

        if not text:
            st.error("⚠️ Ifayela alikwazi ukufundwa. Sicela usebenzise i-.txt, .docx, noma i-.pdf.")
            return

        st.subheader("🔍 Uhlaziyo lwezibhalo")
        st.write("**Okokuqala kwe-1000 izinhlamvu ukuze uqinisekise:**")
        st.text(text[:1000])

        if st.button("📊 Uhlumagama (Wordlist)"):
            words = text.split()
            word_freq = Counter(words)
            sorted_word_freq = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
            st.dataframe(sorted_word_freq, use_container_width=True)

        search_word = st.text_input("✍️ Faka igama ozothungatha ngalo (Concordance):")
        if search_word:
            concordance_list = get_concordance(text, search_word)
            st.write(f"**Imvumelwano yegama elithi '{search_word}':**")
            for line in concordance_list:
                st.markdown(line.replace(search_word, f"**{search_word}**"))

        if st.button("🎨 Amafumagama (Wordcloud)"):
            wordcloud = WordCloud(width=800, height=800, background_color="white").generate(text)
            fig, ax = plt.subplots(figsize=(8, 8))
            ax.imshow(wordcloud, interpolation="bilinear")
            ax.axis("off")
            st.pyplot(fig)

if __name__ == "__main__":
    main()
