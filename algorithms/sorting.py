SORT_BY_NAME = "name"
SORT_BY_ARTIST="artist"
SORT_BY_DURATION="duration"

def normalize_text(text):
    return text.lower()
# Tạo hàm tìm kiếm
def search_by_name(node):
    s =node.song
    return (normalize_text(s.name),normalize_text(s.artist),s.duration)
def search_by_artist ( node ) :
    s = node.song
    return (normalize_text(s.artist),normalize_text(s.name),s.duration)
def search_by_duration(node):
    s= node.song
    return (s.duration,normalize_text(s.name),normalize_text(s.artist))

# Hàm xác định sử dụng hàm tìm kiếm nào
def get_search_function(criterion):
    if callable(criterion):
        return criterion
    if criterion in ("name","ten"):
        return search_by_name
    if criterion in ("artist","nghe_si"):
        return search_by_artist
    if criterion in ("duration","thoi_luong"):
        return search_by_duration
    raise ValueError(...)

# Merge Sort trên mảng nếu k gọi hàm thì sẽ mặc định là sắp xếp theo tên
def merge_sort_array(arr, criterion=SORT_BY_NAME):
    search= get_search_function(criterion) 
    'Xác định tiêu chí sắp xếp'
    return _sort_array(list(arr),search) 
'Thực hiện 1 mảng mới chứa phần tử arr sau khi merge sort theo tiêu chí'

def _sort_array(arr,search):
    n=len(arr)
    if n <=1:
        return arr
    mid=n//2
    left=_sort_array(arr[:mid],search)
    right=_sort_array(arr[mid:],search)
    return _merge_arrays(left,right,search)
"Sắp xếp"
def _merge_arrays(left,right,search):
    result=[] #mảng chứa kết quả sau khi trộn#
    i=j=0
    nl,nr=len(left),len(right)
    while i<nl and j<nr:
        if search(right[j]) < search(left[i]):
            result.append(right[j])
            j +=1
        else:
            result.append(left[i])
            i +=1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

## MERGE SORT TRÊN DANH SÁCH MÓC NỐI ĐÔI VÒNG 
"Sắp xếp playlist bằng nối các con chỏ của các Node cũ"
def merge_sort_list(playlist, criterion=SORT_BY_NAME):
    search=get_search_function(criterion)
    if playlist.head is None or playlist.head is playlist.tail:
        return playlist
    playlist.break_circle()   #mở vòng: tail.next=None
    head=_sort_linked(playlist.head,search)
    #Khới tạo 3 biến để chuẩn bị duyệt qua danh sách liên kết hiện có và khôi phục con trỏ prev"

    prev=None
    node=head
    count=0  ##biến đếm##
    while node is not None:
        node.prev=prev
        prev=node
        node=node.next
        count +=1
    playlist.head=head
    playlist.tail=prev
    playlist.size=count

    playlist.close_circle()
    return playlist

def _sort_linked(head,key):
##Điều kiện dừng##
    if head is None or head.next is None:
        return head
    mid=_split_middle(head)
    left=_sort_linked(head,key)
    right=_sort_linked(mid,key)
    return _merge_lists(left,right,key)

def _split_middle(head):
    slow=head
    fast=head.next

    while fast is not None and fast.next is not None:
        slow=slow.next
        fast=fast.next.next

    second=slow.next
    slow.next=None
    return second

def _merge_lists(a,b, search):
    head=tail=None
    while a is not None and b is not None:
        if search(b)<search(a):
            pick=b
            b=b.next
        else:
            pick =a
            a=a.next
        if tail is None:
            head=pick
        else:
            tail.next=pick
        tail=pick    
    rest=a if a is not None else b
    if tail is None:
        return rest
    tail.next=rest
    return head








