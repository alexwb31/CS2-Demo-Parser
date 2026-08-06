from cs2demo.parser import load_demo #type: ignore 

def main():
    print("Imported load_demo sucessfuly!")
    dem = load_demo(input("enter a path to a demo file: "))
    print(dem)

if __name__ == "__main__":
    main()