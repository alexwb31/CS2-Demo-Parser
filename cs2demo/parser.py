from awpy import Demo
from pathlib import Path

def load_demo(path):
    resolved_path = Path(path).resolve() #absolute Path obj
    resolved_path_str = str(resolved_path)

    #Checks to confirm a .dem file was passed
    if resolved_path.suffix.lower() != ".dem":
        raise ValueError(f"Expected a demo file(.dem), got {resolved_path}")

    try: 
        demo_obj = Demo(resolved_path_str)
        demo_obj.parse()
    except (KeyboardInterrupt, SystemExit, FileNotFoundError):
        raise
    except BaseException as e:
        # Couldn't import pyo3_runtime.PanicException
        # fingerprints Rust Panics by module and name instead
        if type(e).__module__ == "pyo3_runtime" and type(e).__name__ == "PanicException":
            raise RuntimeError(f"Demo file appears corrupt or unparseable at {resolved_path}") from e
        raise

    return demo_obj


def main():
    
    # dem = load_demo(input("enter a path to a demo file: "))
    # print(dem)
    pass

if __name__ == "__main__":
    main()