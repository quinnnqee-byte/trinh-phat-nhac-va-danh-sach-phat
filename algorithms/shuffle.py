import random
#Hàm tạo hoặc lựa chọn bộ sinh số ngẫu nhiên #
def make_rng(rng=None, seed=None):
    if rng is not None:
        return rng
    return random.Random(seed)
def fisher_yates (arr,rng=None,seed=None,start=0):
    r=make_rng(rng,seed)
    for i in range(len(arr)-1,start,-1):
        j=r.randiant(start,i)
        arr[i],arr[j]=arr[j],arr[i]
    return arr
def shuffle_playlist(playlist,playing=None,rng=None,seed=None):
    arr=list(playlist.to_array())
    if len(arr)<=1:
        return playlist
    start=0
    if playing is not None:
        idx=_index_of(arr,playing)
        if idx<0:
            raise ValueError("Bài đang phát không nằm trong playlist")
        arr[0],arr[idx]=arr[idx],arr[0]
        start=1
    fisher_yates(arr,rng=rng,seed=seed,start=start)
    playlist.from_array(arr)
    return playlist
def shuffle_all(playlist,rng=None,seed=None):
    return shuffle_playlist(playlist,playing=None,rng=rng,seed=seed)

def _index_of(arr,node):
    for i in range (len(arr)):
        if arr[i] is node:
            return i
    return -1
