from setuptools import setup, find_packages

setup(
    name="five-elements-match",
    version="2.0.0",
    description="Match your birth chart with Five Elements to find the best district to live in — worldwide",
    long_description=open("README.md", "r", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="Louis Beaton",
    url="https://github.com/yourusername/five-elements-match",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "five_elements_match": ["cities/*.json"],
    },
    python_requires=">=3.8",
    install_requires=[],
    entry_points={
        "console_scripts": [
            "five-match=five_elements_match.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Topic :: Religion",
        "Topic :: Sociology",
    ],
    license="MIT",
)
