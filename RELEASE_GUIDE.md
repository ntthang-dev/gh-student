# Release and Distribution Guide for gh-student

This guide explains how to compile the customized, Vietnamese-localized `gh-student` CLI tool and publish it as a GitHub CLI extension so students can download and install it.

---

## 1. Local Compilation

Ensure you have Go installed (version 1.26 or later). Run these commands from the `cli/gh-student` directory:

### Windows (64-bit Intel/AMD)
```bash
cd cli/gh-student
GOOS=windows GOARCH=amd64 go build -o gh-student.exe
```

### macOS (Apple Silicon - M1/M2/M3)
```bash
cd cli/gh-student
GOOS=darwin GOARCH=arm64 go build -o gh-student
```

### macOS (Intel)
```bash
cd cli/gh-student
GOOS=darwin GOARCH=amd64 go build -o gh-student
```

### Linux (64-bit Intel/AMD)
```bash
cd cli/gh-student
GOOS=linux GOARCH=amd64 go build -o gh-student
```

---

## 2. GitHub CLI Extension Convention (Crucial)

To make it easy for students to install your custom tool, you can distribute it as a **GitHub CLI Extension**. When a student runs `gh student accept ...`, the GitHub CLI (`gh`) searches for a binary named `gh-student` (or `gh-student.exe` on Windows).

If you distribute the extension through a repository named `gh-student` under your GitHub Organization (e.g., `your-university/gh-student`), students can install it with a single command:
```bash
gh extension install your-university/gh-student
```

For this command to work out-of-the-box, **GitHub CLI requires release assets to follow a specific naming convention** so it can auto-select the correct binary for the student's operating system and architecture.

### Asset Naming Convention
Compile your binaries and rename the output files to match this structure before uploading them to the GitHub Release:

1. **Windows (64-bit)**: `gh-student-windows-amd64.exe` (or archive `gh-student-windows-amd64.zip` containing `gh-student.exe`)
2. **macOS (Apple Silicon)**: `gh-student-darwin-arm64.tar.gz` (archive containing the `gh-student` binary)
3. **macOS (Intel)**: `gh-student-darwin-amd64.tar.gz` (archive containing the `gh-student` binary)
4. **Linux (64-bit)**: `gh-student-linux-amd64.tar.gz` (archive containing the `gh-student` binary)

---

## 3. Step-by-Step Release & Publishing Process

Follow these steps to publish your binaries:

### Step 1: Create the Extension Repository
Create a public repository named `gh-student` under your GitHub account/organization (e.g., `github.com/your-university/gh-student`). Push your modified `classroom50` code there or keep it as a dedicated repository for binary releases.

### Step 2: Compile & Package the Binaries
From the `cli/gh-student` folder:
```bash
# 1. Compile for Windows
GOOS=windows GOARCH=amd64 go build -o gh-student-windows-amd64.exe

# 2. Compile and package for macOS (Apple Silicon)
GOOS=darwin GOARCH=arm64 go build -o gh-student
tar -czvf gh-student-darwin-arm64.tar.gz gh-student
rm gh-student

# 3. Compile and package for macOS (Intel)
GOOS=darwin GOARCH=amd64 go build -o gh-student
tar -czvf gh-student-darwin-amd64.tar.gz gh-student
rm gh-student

# 4. Compile and package for Linux
GOOS=linux GOARCH=amd64 go build -o gh-student
tar -czvf gh-student-linux-amd64.tar.gz gh-student
rm gh-student
```

### Step 3: Publish on GitHub
1. Navigate to your `gh-student` repository on GitHub.
2. On the right sidebar, click **Releases** -> **Create a new release** (or **Draft a new release**).
3. Set the **Tag version** (e.g., `v1.0.0`) and target branch.
4. Set the **Release title** (e.g., `Release v1.0.0 - Localized CLI`).
5. In the **Attach binaries** section, drag and drop the following files generated in Step 2:
   - `gh-student-windows-amd64.exe`
   - `gh-student-darwin-arm64.tar.gz`
   - `gh-student-darwin-amd64.tar.gz`
   - `gh-student-linux-amd64.tar.gz`
6. Click **Publish release**.

---

## 4. Student Installation Guide

Provide these simple steps to your students (e.g., in your course syllabus or workspace instructions):

### Prerequisites
Students must have the GitHub CLI (`gh`) and Git installed. They must log in to their GitHub accounts first:
```bash
gh auth login
```

### Installation
Students install your localized tool by running:
```bash
gh extension install your-university/gh-student
```
*Note: Replace `your-university` with your actual GitHub Organization or account name.*

This command automatically queries the latest release on your repository, matches the student's operating system/architecture, downloads the matching precompiled binary, and registers it.

### Verification
Students can verify it works by printing their login status in Vietnamese:
```bash
gh student whoami
```
This will print their authenticated GitHub username.
