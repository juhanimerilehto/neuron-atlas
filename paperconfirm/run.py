import sys
from paperconfirm.common import event
if __name__=='__main__':
    command=sys.argv[1]
    if command=='preflight':
        from paperconfirm.preflight import main
        main()
    elif command=='freeze':
        from paperconfirm.plan import freeze
        from paperconfirm.common import identity
        print(identity(freeze()))
    elif command=='run':
        from paperconfirm.campaign import main
        main()
    else:raise ValueError(command)
