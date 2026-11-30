from setuptools import find_packages, setup


setup(
    name="resumefit",
    version="0.1.0",
    description="Explainable, truth-preserving resume tailoring for a target job description",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "streamlit[pdf]>=1.49,<2",
        "anthropic>=0.40,<3",
        "pypdf>=5,<7",
        "python-docx>=1.1,<2",
    ],
    extras_require={"dev": ["pytest>=8,<10"]},
)
