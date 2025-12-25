import re
import streamlit as st

# ================= PLAYFAIR LOGIC (GIỮ NGUYÊN) =================

def create_key_square(keyword):
    # Clean the keyword: remove non-letters, convert to uppercase, replace J with I
    k = re.sub(r'[^a-zA-Z]', '', keyword).upper().replace('J', 'I')

    letters = []
    seen = set()

    # Add unique letters from keyword
    for c in k:
        if c not in seen:
            seen.add(c)
            letters.append(c)

    # Add remaining letters from alphabet (no J)
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    for c in alphabet:
        if c not in seen:
            seen.add(c)
            letters.append(c)

    # Create 5x5 square
    square = []
    for i in range(25):
        if i % 5 == 0:
            square.append([])
        square[i // 5].append(letters[i])

    return square


def get_position(square, ch):
    for r in range(5):
        for c in range(5):
            if square[r][c] == ch:
                return (r, c)
    raise Exception(f"Character not found in square: {ch}")


def preprocess_plaintext(text):
    # Clean text: remove non-letters, convert to uppercase, replace J with I
    k = re.sub(r'[^a-zA-Z]', '', text).upper().replace('J', 'I')

    digraphs = []
    i = 0

    while i < len(k):
        a = k[i]
        b = k[i + 1] if i + 1 < len(k) else 'X'

        if a == b:
            digraphs.append(a + 'X')
            i += 1
        else:
            digraphs.append(a + b)
            i += 2

    return digraphs


def preprocess_ciphertext(text):
    # Clean text: remove non-letters, convert to uppercase, replace J with I
    k = re.sub(r'[^a-zA-Z]', '', text).upper().replace('J', 'I')

    pairs = []
    for i in range(0, len(k), 2):
        if i + 1 < len(k):
            pairs.append(k[i:i+2])
        else:
            pairs.append(k[i] + 'X')

    return pairs


def playfair_encrypt(plaintext, square):
    digraphs = preprocess_plaintext(plaintext)
    ciphertext = ""

    for pair in digraphs:
        a = pair[0]
        b = pair[1]

        a_row, a_col = get_position(square, a)
        b_row, b_col = get_position(square, b)

        if a_row == b_row:
            ciphertext += square[a_row][(a_col + 1) % 5]
            ciphertext += square[b_row][(b_col + 1) % 5]
        elif a_col == b_col:
            ciphertext += square[(a_row + 1) % 5][a_col]
            ciphertext += square[(b_row + 1) % 5][b_col]
        else:
            ciphertext += square[a_row][b_col]
            ciphertext += square[b_row][a_col]

    return ciphertext, digraphs


def playfair_decrypt(ciphertext, square):
    pairs = preprocess_ciphertext(ciphertext)
    plaintext = ""

    for pair in pairs:
        a = pair[0]
        b = pair[1]

        a_row, a_col = get_position(square, a)
        b_row, b_col = get_position(square, b)

        if a_row == b_row:
            plaintext += square[a_row][(a_col - 1) % 5]
            plaintext += square[b_row][(b_col - 1) % 5]
        elif a_col == b_col:
            plaintext += square[(a_row - 1) % 5][a_col]
            plaintext += square[(b_row - 1) % 5][b_col]
        else:
            plaintext += square[a_row][b_col]
            plaintext += square[b_row][a_col]

    return plaintext, pairs


# ================= STREAMLIT UI =================

def render():
    st.header("Playfair Cipher")

    if "pf_plain" not in st.session_state:
        st.session_state["pf_plain"] = ""
    if "pf_cipher" not in st.session_state:
        st.session_state["pf_cipher"] = ""

    key = st.text_input("Key", placeholder="Nhập key (VD: MONARCHY)")

    col1, col2 = st.columns(2)
    with col1:
        st.session_state["pf_plain"] = st.text_area(
            "Plaintext",
            value=st.session_state["pf_plain"],
            height=140,
            placeholder="Nhập plaintext..."
        )
        enc_btn = st.button("Encrypt", use_container_width=True)

    with col2:
        st.session_state["pf_cipher"] = st.text_area(
            "Ciphertext",
            value=st.session_state["pf_cipher"],
            height=140,
            placeholder="Ciphertext sẽ hiện ở đây..."
        )
        dec_btn = st.button("Decrypt", use_container_width=True)

    show_steps = st.checkbox("Hiện bước (digraphs/pairs)", value=True)
    clear_btn = st.button("Clear", type="secondary", use_container_width=True)

    if clear_btn:
        st.session_state["pf_plain"] = ""
        st.session_state["pf_cipher"] = ""
        st.rerun()

    if not key.strip():
        st.info("Nhập key để tạo Key Square.")
        return

    try:
        square = create_key_square(key)
    except Exception as e:
        st.error(str(e))
        return

    st.markdown("### Key Square (5×5)")
    for r in range(5):
        cols = st.columns(5)
        for c in range(5):
            cols[c].markdown(
                f"""
                <div style="border:1px solid #888;border-radius:10px;padding:10px;
                            text-align:center;font-size:20px;font-weight:700;">
                    {square[r][c]}
                </div>
                """,
                unsafe_allow_html=True
            )

    if enc_btn:
        if not st.session_state["pf_plain"].strip():
            st.warning("Bạn phải nhập Plaintext.")
        else:
            ct, digraphs = playfair_encrypt(st.session_state["pf_plain"], square)
            st.session_state["pf_cipher"] = ct
            st.success("Mã hoá xong.")
            if show_steps:
                st.write("Digraphs:", digraphs)

    if dec_btn:
        if not st.session_state["pf_cipher"].strip():
            st.warning("Bạn phải nhập Ciphertext.")
        else:
            pt, pairs = playfair_decrypt(st.session_state["pf_cipher"], square)
            st.session_state["pf_plain"] = pt
            st.success("Giải mã xong.")
            st.code(pt)
            if show_steps:
                st.write("Pairs:", pairs)
