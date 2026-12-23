# UniTS-Lib 資料檔

這個資料夾放 figshare 資料集裡的全部訓練資料，主體是 UniTS-Lib：4,391 個 DFT 過渡態，其中 415 個含矽，共 42 種元素，每個結構 6 到 231 個原子。計算方法是 B3LYP-D3(BJ)/def2-SVP。repo 其他檔案是作者的程式碼，原樣保留。

## 還原資料檔

`UniTS_Lib.npy` 有 1.44 GB，超過 GitHub 單檔 100 MB 的上限，所以用 xz 無損壓縮後切成分割檔。clone 之後先還原，需要約 1.6 GB 的硬碟空間：

```bash
python dataset/restore.py
```

腳本只用 Python 標準函式庫，會核對 figshare 公布的 MD5，不符就不產生檔案。

Transition1x 是作者打包好的壓縮檔，直接解開即可：

```bash
tar -xzf dataset/transition1x.tar.gz -C dataset
```

## 讀取

需要 `numpy`、`rdkit` 和 `torch`：

```python
import numpy as np

data = np.load("dataset/UniTS_Lib.npy", allow_pickle=True)
ts = data[0]
print(ts["atoms"], ts["inpt_orien"], ts["energy"], ts["freqs"][0])
```

這些 `.npy` 是 pickle 格式，讀取時可以執行其中的程式碼。收錄前逐檔檢查過，裡面只有 numpy、RDKit、PyTorch 和 `OrderedDict` 的資料物件；MD5 相符就是同一份檔案。

每一筆是一個 dict：

| 欄位 | 內容 |
|---|---|
| `atoms` | 原子序 |
| `inpt_orien`、`std_orien` | 座標（Å），分別是 Gaussian 的 input 和 standard orientation |
| `energy` | 電子能量（Hartree） |
| `forces` | 各原子受力 |
| `freqs`、`modes` | 振動頻率（cm⁻¹）和振動模式，負值是虛頻 |
| `TCH`、`TCG` | 焓和自由能的熱校正（Hartree） |
| `chrg`、`mult` | 電荷、自旋多重度 |
| `rdmol` | RDKit 分子物件 |
| `rct_idx` | 反應中心的原子編號，從 0 起算 |
| `graph_feat` | 模型用的圖特徵，6 個 PyTorch 張量 |

欄位說明是依欄位名稱、數值和作者的程式碼整理的，figshare 沒有附欄位文件。

使用前要注意：

- **有 104 筆的 `freqs` 和 `modes` 串接了兩次頻率計算**，長度是 2×(3N−6)，直接數負值會多算虛頻。請只取最後 3N−6 個，例如 `ts["freqs"][-(3 * len(ts["atoms"]) - 6):]`。這樣數，4,391 筆都剛好 1 個虛頻。
- **訓練設定要的是另一個檔名。** `config/train_hiegnn_unitslib_*.json` 讀的是 `units_lib_0.npy`，要先用 `notebook/process_dataset.ipynb` 從 `UniTS_Lib.npy` 產生。

## 檔案

| 檔案 | 內容 | 原始大小（bytes） | figshare 的 MD5 |
|---|---|---:|---|
| `UniTS_Lib.npy.xz.part*` | 還原後是 `UniTS_Lib.npy`：4,391 個過渡態 | 1,439,687,943 | `e7b0d2c92851a5a2c6566efa5b305acf` |
| `da_reaction_0.npy.xz.part*` | 還原後是 `da_reaction_0.npy`：[3+2] 環加成的過渡態，5,269 筆 | 100,065,703 | `6045eebdf165d519f54dcd53d11f347e` |
| `transition1x.tar.gz` | 作者處理過的 Transition1x：訓練 9,000 筆、測試 1,073 筆，以及反應編號 | 17,759,992 | `2981460bdb2904c191c9955a2bea0cfd` |
| `data_source.csv` | 資料來源論文的 DOI，來自作者的程式碼 repo | 18,902 | — |

`SHA256SUMS` 是這個資料夾裡各檔案的 SHA-256，可在 `dataset/` 裡執行 `sha256sum -c SHA256SUMS` 核對。

## 沒有收錄

UniTS-Gen 的模型權重（9 個 `.tar.gz`，共 1.92 GB）沒有放進來。需要產生過渡態或重現論文結果時，請到 [figshare](https://doi.org/10.6084/m9.figshare.31338676) 下載，放進 `units/model_path/`。

## 來源與授權

- **資料：** Xu, Li-Cheng; An, Junyi; Liu, Weiqi; Shi, Yun-Fei; Ji, Chong-Lei; Cao, Fenglei; Qi, Yuan. *UniTS-Lib and model weights for UniTS-Gen.* figshare, 2026-09-28. https://doi.org/10.6084/m9.figshare.31338676.v1 。授權是 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。內容沒有修改，只把 `.npy` 檔壓縮並切割。
- **論文：** *Automated transition state generation for mechanistic exploration in organic synthesis.* Nature Communications, 2026. https://doi.org/10.1038/s41467-026-77230-8
- **程式碼：** [licheng-xu-echo/UniTS](https://github.com/licheng-xu-echo/UniTS)，commit `a714702`，授權是 MIT（見根目錄的 `LICENSE`）。
