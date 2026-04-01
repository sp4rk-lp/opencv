from blind_watermark import WaterMark

# 定义为全局变量
wm= 'paff cytus2'

def encode():
    bwm1 = WaterMark(password_wm=1, password_img=1)
    bwm1.read_img('./test.png')
    bwm1.read_wm(wm, mode='str')  # 使用全局变量
    bwm1.embed('./output.png')
    len_wm = len(bwm1.wm_bit)
    print(f"水印嵌入完成！水印长度: {len_wm}")
    return len_wm

def decode():
    bwm1 = WaterMark(password_wm=1, password_img=1)
    wm_extract = bwm1.extract('output.png', wm_shape=87, mode='str')
    print(f"提取的水印: {wm_extract}")
    if wm == wm_extract:
        print("水印验证成功！")
    else:
        print("水印验证失败！")

if __name__ == "__main__":
    #encode()
    decode()