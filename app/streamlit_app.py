
import streamlit as st
import cv2
import numpy as np
from PIL import Image
from io import BytesIO


st.set_page_config(
    page_title="Image Filtering System",
    page_icon="🖼️",
    layout="wide"
)

# -------------------- Custom Styling --------------------

st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: #17365D;
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        color: #64748b;
        font-size: 17px;
        margin-bottom: 30px;
    }

    .section-title {
        color: #17365D;
        font-size: 25px;
        font-weight: 700;
        margin-top: 15px;
    }

    .filter-description {
        color: #64748b;
        font-size: 14px;
        margin-bottom: 12px;
    }

    div.stDownloadButton > button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# -------------------- Header --------------------

st.markdown(
    '<div class="main-title">🖼️ Image Filtering System</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Distributed Image Processing using Serial, MPI and Ray'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# -------------------- Image Upload --------------------

st.markdown(
    '<div class="section-title">📤 Upload Your Image</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Choose an image to process",
    type=["jpg", "jpeg", "png"]
)


if uploaded_file is not None:

    # Read original image
    image = Image.open(uploaded_file).convert("RGB")
    image_array = np.array(image)

    # Convert RGB to BGR for OpenCV
    original = cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2BGR
    )

    height, width = image_array.shape[:2]

    st.caption(f"Image dimensions: {width} × {height} pixels")

    # -------------------- Original Image --------------------

    st.markdown(
        '<div class="section-title">🖼️ Original Image</div>',
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 2, 1])

    with center:
        st.image(
            image,
            use_container_width=True
        )

    st.divider()

    # -------------------- Independent Filters --------------------

    st.markdown(
        '<div class="section-title">✨ Filtering Results</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Each filter is applied independently to the original image."
    )

    # 1. Grayscale
    gray = cv2.cvtColor(
        original,
        cv2.COLOR_BGR2GRAY
    )

    # 2. Gaussian Blur - directly from original
    blurred = cv2.GaussianBlur(
        original,
        (5, 5),
        0
    )

    # 3. Canny Edges - from original grayscale
    edges = cv2.Canny(
        gray,
        100,
        200
    )

    # 4. CLAHE - preserve original colors using LAB
    lab = cv2.cvtColor(
        original,
        cv2.COLOR_BGR2LAB
    )

    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced_l = clahe.apply(l_channel)

    enhanced_lab = cv2.merge(
        (enhanced_l, a_channel, b_channel)
    )

    enhanced = cv2.cvtColor(
        enhanced_lab,
        cv2.COLOR_LAB2BGR
    )

    # Convert color results to RGB for Streamlit
    blurred_rgb = cv2.cvtColor(
        blurred,
        cv2.COLOR_BGR2RGB
    )

    enhanced_rgb = cv2.cvtColor(
        enhanced,
        cv2.COLOR_BGR2RGB
    )

    results = [
        {
            "name": "1. Grayscale",
            "description": "Converts the original image to black and white.",
            "image": gray,
            "filename": "grayscale.png",
            "is_rgb": False
        },
        {
            "name": "2. Gaussian Blur",
            "description": "Applies a 5×5 Gaussian blur to the original image.",
            "image": blurred_rgb,
            "filename": "gaussian_blur.png",
            "is_rgb": True
        },
        {
            "name": "3. Canny Edges",
            "description": "Detects edges from the original grayscale image.",
            "image": edges,
            "filename": "canny_edges.png",
            "is_rgb": False
        },
        {
            "name": "4. CLAHE Enhancement",
            "description": "Enhances image contrast while preserving colors.",
            "image": enhanced_rgb,
            "filename": "clahe_enhanced.png",
            "is_rgb": True
        }
    ]

    # -------------------- Display Results --------------------

    for i in range(0, 4, 2):

        col1, col2 = st.columns(2, gap="large")

        for col, result in zip(
            [col1, col2],
            results[i:i + 2]
        ):

            with col:

                with st.container(border=True):

                    st.subheader(result["name"])

                    st.caption(result["description"])

                    st.image(
                        result["image"],
                        use_container_width=True
                    )

                    # Correct color conversion before PNG encoding
                    output = result["image"]

                    if result["is_rgb"]:
                        output = cv2.cvtColor(
                            output,
                            cv2.COLOR_RGB2BGR
                        )

                    success, encoded = cv2.imencode(
                        ".png",
                        output
                    )

                    if success:
                        st.download_button(
                            label="⬇️ Download Result",
                            data=encoded.tobytes(),
                            file_name=result["filename"],
                            mime="image/png",
                            key=f"download_{result['filename']}"
                        )

else:

    st.info(
        "👆 Upload an image above to see the four filtering results."
    )

    st.markdown(
        """
        **Available Filters**

        - Grayscale
        - Gaussian Blur
        - Canny Edge Detection
        - CLAHE Contrast Enhancement
        """
    )
