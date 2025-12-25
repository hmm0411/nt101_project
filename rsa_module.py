import base64
import random
import streamlit as st

# ================= RSA LOGIC (GIỮ NGUYÊN) =================

def mod_pow(a, b, m):
    result = 1
    a %= m
    while b > 0:
        if b & 1:
            result = (result * a) % m
        a = (a * a) % m
        b >>= 1
    return result


def is_prime(n, k=32):
    if n < 2:
        return False

    small = [2, 3, 5, 7, 11, 13, 17, 19, 23]
    if n in small:
        return True

    for p in small:
        if n % p == 0:
            return False

    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d >>= 1

    for _ in range(k):
        a = random.randint(2, n - 2)
        x = mod_pow(a, d, n)
        if x in (1, n - 1):
            continue

        for _ in range(r - 1):
            x = mod_pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False

    return True


def generate_prime(bits):
    while True:
        num = random.getrandbits(bits)
        num |= (1 << (bits - 1)) | 1
        if is_prime(num):
            return num


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def mod_inverse(a, m):
    g, x, y = egcd(a, m)
    if g != 1:
        raise Exception("No inverse exists")
    return x % m


def generate_rsa_keys(key_size=512):
    p = generate_prime(key_size // 2)
    q = generate_prime(key_size // 2)

    n = p * q
    phi_n = (p - 1) * (q - 1)

    e = 65537
    while gcd(e, phi_n) != 1:
        e += 2

    d = mod_inverse(e, phi_n)
    return (e, n), (d, n)


def rsa_encrypt_block(pub, data: bytes):
    e, n = pub
    m = int.from_bytes(data, "big")
    c = mod_pow(m, e, n)
    return c.to_bytes((c.bit_length() + 7) // 8, "big")


def rsa_decrypt_block(priv, data: bytes):
    d, n = priv
    c = int.from_bytes(data, "big")
    m = mod_pow(c, d, n)
    return m.to_bytes((m.bit_length() + 7) // 8, "big")


def rsa_encrypt_text(pub, text, key_size=512):
    block_size = (key_size // 8) - 1
    encrypted_blocks = []

    raw = text.encode()
    for i in range(0, len(raw), block_size):
        block = raw[i:i + block_size]
        encrypted = rsa_encrypt_block(pub, block)
        encrypted_blocks.append(base64.b64encode(encrypted).decode())

    return "|".join(encrypted_blocks)


def rsa_decrypt_text(priv, cipher_text):
    encrypted_blocks = cipher_text.split("|")
    decrypted_text = ""

    for block in encrypted_blocks:
        try:
            cipher = base64.b64decode(block)
            decrypted = rsa_decrypt_block(priv, cipher)
            decrypted_text += decrypted.rstrip(b'\x00').decode()
        except:
            pass

    return decrypted_text


# ================= STREAMLIT UI =================

def render():
    st.header("RSA Encryption/Decryption")

    if "rsa_pub" not in st.session_state:
        st.session_state["rsa_pub"] = None
    if "rsa_priv" not in st.session_state:
        st.session_state["rsa_priv"] = None
    if "rsa_bits" not in st.session_state:
        st.session_state["rsa_bits"] = 512
    if "rsa_cipher" not in st.session_state:
        st.session_state["rsa_cipher"] = ""
    if "rsa_decrypted" not in st.session_state:
        st.session_state["rsa_decrypted"] = ""

    col1, col2 = st.columns([1, 1])
    with col1:
        bits = st.selectbox("Key Size (bits)", [512, 1024, 2048],
                            index=[512, 1024, 2048].index(st.session_state["rsa_bits"]))
    with col2:
        gen = st.button("Generate Keys", use_container_width=True)

    if gen:
        st.session_state["rsa_bits"] = int(bits)
        with st.spinner("Generating keys..."):
            pub, priv = generate_rsa_keys(st.session_state["rsa_bits"])
        st.session_state["rsa_pub"] = pub
        st.session_state["rsa_priv"] = priv
        st.success("Keys generated!")

    pub = st.session_state["rsa_pub"]
    priv = st.session_state["rsa_priv"]
    key_bits = st.session_state["rsa_bits"]

    st.subheader("Keys")
    if pub:
        st.markdown("**Public Key (e, n)**")
        st.code(f"e = {pub[0]}\nn = {pub[1]}")
    else:
        st.info("Chưa có Public Key.")

    if priv:
        st.markdown("**Private Key (d, n)**")
        st.code(f"d = {priv[0]}\nn = {priv[1]}")
    else:
        st.info("Chưa có Private Key.")

    st.divider()

    st.subheader("Save / Load Keys")
    colS, colL = st.columns(2)

    with colS:
        if pub and priv:
            content = (
                f"=== RSA Keys (Key Size: {key_bits} bits) ===\n\n"
                f"PUBLIC KEY:\ne = {pub[0]}\nn = {pub[1]}\n\n"
                f"PRIVATE KEY:\nd = {priv[0]}\nn = {priv[1]}\n"
            )
            st.download_button(
                "Download keys.txt",
                data=content.encode("utf-8"),
                file_name="rsa_keys.txt",
                mime="text/plain",
                use_container_width=True
            )
        else:
            st.button("Download keys.txt", disabled=True, use_container_width=True)

    with colL:
        up = st.file_uploader("Upload keys.txt", type=["txt"])
        if up is not None:
            text = up.read().decode("utf-8", errors="ignore")
            e = d = n = None
            for line in text.splitlines():
                line = line.strip()
                if line.startswith("e ="):
                    e = int(line.split("=", 1)[1].strip())
                elif line.startswith("d ="):
                    d = int(line.split("=", 1)[1].strip())
                elif line.startswith("n ="):
                    n = int(line.split("=", 1)[1].strip())

            if e and d and n:
                st.session_state["rsa_pub"] = (e, n)
                st.session_state["rsa_priv"] = (d, n)
                st.success("Loaded keys successfully!")
            else:
                st.error("Invalid key file format (missing e/d/n).")

    st.divider()

    st.subheader("Encryption")
    plain = st.text_area("Plaintext", height=120, placeholder="Nhập plaintext...")

    if st.button("Encrypt", use_container_width=True):
        if not pub:
            st.warning("Generate/Load Public Key trước.")
        elif not plain.strip():
            st.warning("Nhập plaintext.")
        else:
            ct = rsa_encrypt_text(pub, plain, key_bits)
            st.session_state["rsa_cipher"] = ct
            st.success("Encrypted!")

    st.markdown("**Ciphertext**")
    st.code(st.session_state["rsa_cipher"])

    st.subheader("Decryption")
    cipher_in = st.text_area("Ciphertext input", height=120, value=st.session_state["rsa_cipher"])

    if st.button("Decrypt", use_container_width=True):
        if not priv:
            st.warning("Generate/Load Private Key trước.")
        elif not cipher_in.strip():
            st.warning("Nhập ciphertext.")
        else:
            pt = rsa_decrypt_text(priv, cipher_in)
            st.session_state["rsa_decrypted"] = pt
            st.success("Decrypted!")

    st.markdown("**Decrypted Text**")
    st.code(st.session_state["rsa_decrypted"])

    if st.button("Clear", type="secondary", use_container_width=True):
        st.session_state["rsa_cipher"] = ""
        st.session_state["rsa_decrypted"] = ""
        st.rerun()
