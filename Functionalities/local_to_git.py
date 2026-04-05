import os
import subprocess
import shutil

def push_with_folder_structure():
    # 1. Get user input
    target_path = input("Enter the full path of the local folder: ").strip().rstrip('/\\')
    repo_url = input("Enter the target Git Repo URL: ").strip()
    
    if not os.path.exists(target_path):
        print(f"Error: Path '{target_path}' not found.")
        return

    # Get parent info
    parent_dir = os.path.dirname(target_path)
    folder_name = os.path.basename(target_path)
    
    try:
        # --- STEP 1: DEEP CLEAN NESTED METADATA ---
        print(f"Cleaning all hidden .git data inside {folder_name}...")
        for root, dirs, files in os.walk(target_path, topdown=False):
            if '.git' in dirs:
                shutil.rmtree(os.path.join(root, '.git'), ignore_errors=True)

        # --- STEP 2: OPERATE FROM PARENT DIRECTORY ---
        os.chdir(parent_dir)
        
        # If the parent is already a git repo, we reset it to be safe
        if os.path.exists(".git"):
            shutil.rmtree(".git", ignore_errors=True)
            
        print(f"Initializing Git in {parent_dir}...")
        subprocess.run(["git", "init"], check=True)
        
        # --- STEP 3: ADD THE FOLDER ITSELF ---
        print(f"Adding the folder '{folder_name}' specifically...")
        # Adding the folder name ensures the folder structure is preserved on Git
        subprocess.run(["git", "add", folder_name], check=True)

        # --- STEP 4: COMMIT AND PUSH ---
        subprocess.run(["git", "commit", "-m", f"Upload {folder_name} folder and contents"], check=True)
        
        print(f"Pushing to {repo_url}...")
        subprocess.run(["git", "remote", "add", "origin", repo_url], check=True)
        subprocess.run(["git", "branch", "-M", "main"], check=True)
        
        # Force push to overwrite the 'files-only' version currently on Git
        subprocess.run(["git", "push", "-u", "origin", "main", "--force"], check=True)

        print(f"\nSUCCESS! You should now see the folder '{folder_name}' in your repository.")

    except Exception as e:
        print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    push_with_folder_structure()
