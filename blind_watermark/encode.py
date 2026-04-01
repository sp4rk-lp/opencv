from blind_watermark import WaterMark

# 嵌入水印
bwm1 = WaterMark(password_wm=1, password_img=1)
bwm1.read_img('./test.png')
wm = 'paff cytus2'
bwm1.read_wm(wm, mode='str')
bwm1.embed('./output.png')
len_wm = len(bwm1.wm_bit)


