import os
import subprocess
import shutil
import stat

# Fixes Windows "Access Denied" for hidden .git files
def remove_readonly(func, path, excinfo):
    os.chmod(path, stat.S_IWRITE)
    func(path)

def download_from_git():
    repo_url = input("Enter the Git Repo URL: ").strip()
    git_path = input("Enter repo path (e.g. folder/file.py or leave EMPTY): ").strip().rstrip('/')
    local_dest = input("Enter local folder path to save into: ").strip()

    if not os.path.exists(local_dest):
        os.makedirs(local_dest)

    temp_dir = os.path.join(local_dest, "temp_git_process")

    try:
        # 1. Clean up any old temp data
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, onerror=remove_readonly)

        # 2. Downloading everything or specific file/folder
        if not git_path:
            print(f"\n[1/2] Downloading FULL repository...")
            subprocess.run(["git", "clone", "--depth", "1", repo_url, temp_dir], check=True)
            source_root = temp_dir
        else:
            print(f"\n[1/2] Fetching specific path: {git_path}...")
            os.makedirs(temp_dir)
            os.chdir(temp_dir)
            subprocess.run(["git", "init"], check=True)
            subprocess.run(["git", "remote", "add", "origin", repo_url], check=True)
            subprocess.run(["git", "config", "core.sparseCheckout", "true"], check=True)
            
            with open(os.path.join(".git", "info", "sparse-checkout"), "w") as f:
                f.write(git_path + "\n")

            # Try pulling from main or master
            result = subprocess.run(["git", "pull", "origin", "main"], capture_output=True)
            if result.returncode != 0:
                subprocess.run(["git", "pull", "origin", "master"], check=True)
            
            source_root = os.path.join(temp_dir, git_path)

        # 3. Final Move (Fixes WinError 3)
        print(f"[2/2] Finalizing download...")
        if not os.path.exists(source_root):
            print(f"\nERROR: Could not find '{git_path}' in the repository. Check spelling!")
            return

        if os.path.isfile(source_root):
            # If it's a file, move it directly to the local folder
            print(f"Moving file: {os.path.basename(git_path)}")
            shutil.move(source_root, os.path.join(local_dest, os.path.basename(git_path)))
        else:
            # If it's a folder, preserve the folder name
            target_folder = os.path.join(local_dest, os.path.basename(git_path)) if git_path else local_dest
            if os.path.exists(target_folder) and target_folder != local_dest:
                shutil.rmtree(target_folder, onerror=remove_readonly)
            
            if not git_path:
                # For full repo, move all contents
                for item in os.listdir(temp_dir):
                    shutil.move(os.path.join(temp_dir, item), os.path.join(local_dest, item))
            else:
                shutil.move(source_root, target_folder)

        print(f"\nSUCCESS! Downloaded to: {local_dest}")

    except Exception as e:
        print(f"\nAn error occurred: {e}")
    finally:
        # Move back to original dir and clean up
        os.chdir(local_dest)
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, onerror=remove_readonly)

if __name__ == "__main__":
    download_from_git()
