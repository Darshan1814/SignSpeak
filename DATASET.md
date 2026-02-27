# Dataset Setup Instructions

The ASL dataset is not included in the repository due to its size (80MB, 4700+ images).

## Option 1: Use Your Own Dataset
Place your ASL training images in the `dataset/` folder with the following structure:
```
dataset/
├── A/
│   ├── 0.jpg
│   ├── 1.jpg
│   └── ...
├── B/
├── C/
...
└── Z/
```

## Option 2: Download from Source
If you have the dataset hosted elsewhere (Google Drive, Dropbox, etc.), download and extract it to the `dataset/` folder.

## Dataset Structure
- Each letter (A-Z) should have its own folder
- Each folder contains ~180 training images
- Images should be in JPG format
- Total size: ~80MB
