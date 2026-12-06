import os
import sys
import hashlib

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(script_dir, "entry.png")
    
    if not os.path.exists(src_path):
        print(f"Error: entry.png not found at {src_path}", file=sys.stderr)
        sys.exit(1)
        
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    
    dst_path = os.path.join(outdir, "entry.png")
    
    with open(src_path, "rb") as f:
        data = f.read()
        
    with open(dst_path, "wb") as f:
        f.write(data)
        
    byte_count = len(data)
    digest = hashlib.sha256(data).hexdigest()
    
    print(f"Byte count: {byte_count}")
    print(f"SHA-256: {digest}")

if __name__ == "__main__":
    main()
