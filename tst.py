def tst(fielpath):
    with open(fielpath, 'r') as f:
        data = f.readlines()

    return data


print(tst("/home/hamzabouzian/dev/1337/42_projects/fly_in/maps/easy/03_basic_capacity.txt"))
