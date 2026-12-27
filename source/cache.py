import sys,build,pickle
st=sys.argv[1]; pickle.dump(build.Font(st),open(f'run/{st}.pkl','wb'))
