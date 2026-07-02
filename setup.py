from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="dnsaudit",
    version="1.0.0",
    author="Esteban Borges",
    author_email="esteban@dnsaudit.io",
    description="Official Python SDK for the DNSAudit API",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/dnsauditio/dnsaudit-python-sdk",
    packages=find_packages(),
    install_requires=[
        "httpx>=0.24.0",
    ],
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Intended Audience :: Developers",
        "Topic :: Security",
    ],
    python_requires=">=3.8",
)
