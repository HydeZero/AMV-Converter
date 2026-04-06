import subprocess
import os
import multiprocessing
import time

list_of_subprocesses: list[subprocess.Popen] = []

print("Video To AMV converter")

print("All videos in a directory will be converted to 320:240 AMV videos. Please ensure they are compiled")

sub_limit = multiprocessing.cpu_count() # divide by 2 because oh my gosh its so cpu taxing

print("Converting with", sub_limit, "processes")

conversion_list = []

where_from = input("Where? ")

def get_files(top_dir: str):
    global conversion_list
    for dirpath, dirnames, filenames, in os.walk(top_dir):
        for filename in filenames:
            conversion_list.append(dirpath + "\\" + filename)
        for dirname in dirnames:
            get_files(dirpath + "\\" + dirname)

get_files(where_from)

convert_to = []

where_to = input("Where To? (blank for same dir) ")

for file in conversion_list:
    convert_to_temp = file.split(".")
    convert_to_temp[-1] = "amv"
    convert_to.append(".".join(convert_to_temp))

if where_to != "":
    for i in range(0, len(convert_to)):
        convert_to[i] = convert_to[i].replace(where_from, where_to)

conversion_dict = {}

for i in range(0, len(conversion_list)):
    from_conv = conversion_list[i]
    to_conv = convert_to[i]
    conversion_dict.update({from_conv: to_conv})
    dir_setup = conversion_dict[from_conv].split("\\")
    cur_dir = ""
    for item in dir_setup:
        cur_dir = cur_dir + "\\" + item
        if cur_dir.startswith("\\"):
            cur_dir = cur_dir.removeprefix("\\")
        if cur_dir.endswith(".amv"):
            break # We are done
        if not os.path.exists(cur_dir):
            if cur_dir == dir_setup[0]: # this means the drive letter is it.
                print("Drive not plugged in")
                exit()
            os.mkdir(cur_dir)
            print("Created", cur_dir)
        else:
            continue


iterations = 0

while True:
    keys_to_remove = []
    for from_conversion in conversion_dict:
        print(f"\rConverting {len(list_of_subprocesses)} files...", end="")
        iterations += 1
        if len(list_of_subprocesses) < sub_limit:
            list_of_subprocesses.append(subprocess.Popen(["ffmpeg", '-y', "-i", from_conversion, # Convert the video inputted...
                                                          "-vf", "scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:(ow-iw)/2:(oh-ih)/2", # ... scaling it down to 320x240, letterboxxing it if needed...
                                                          "-f", "amv", # ... and saving the output file as an amv...
                                                          "-r", "30", # ... with 30fps... 
                                                          "-ac", "1", # ... in mono...
                                                          "-ar", "22050", # ... at 22050 hz...
                                                          "-block_size", "735", # ... block size 735...
                                                          '-acodec', 'adpcm_ima_amv', # ... in the adpcv_ima_amv audio format...
                                                          conversion_dict[from_conversion]], # ... in the output location.
                                                          stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)) # also make ffmpeg shut.
            keys_to_remove.append(from_conversion)
        list_to_remove = []
        for i in range(0, len(list_of_subprocesses)):
            status = list_of_subprocesses[i].poll()
            if status is None:
                pass
            elif status == 0:
                print("\nCONVERSION DONE!", list_of_subprocesses[i].args[3])
                list_to_remove.append(i)
            elif status != 0:
                print("ERROR!")
                raise Exception("Conversion error")
        for item in list_to_remove:
            try:
                list_of_subprocesses.pop(item)
            except IndexError as e:
                print("Index error, won't harm anything. We can repoll and delete it again.") 
        time.sleep(0.1) # delay to prevent cpu explosion
    for key in keys_to_remove:
        conversion_dict.pop(key)
                
    if ( len(conversion_list) == 0 ) and ( len(list_of_subprocesses) == 0 ):
        break

print("\nDone converting!")