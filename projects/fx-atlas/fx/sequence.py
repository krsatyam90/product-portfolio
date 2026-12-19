"""Small CPU sequence benchmarks, fixed architecture and training budget."""
import numpy as np
import torch
from torch import nn
from sklearn.preprocessing import StandardScaler
from .model import FEATURES

class SequenceNet(nn.Module):
    def __init__(self,dim,kind):
        super().__init__(); self.kind=kind
        if kind=='LSTM': self.encoder=nn.LSTM(dim,16,batch_first=True); self.head=nn.Linear(16,1)
        elif kind=='GRU': self.encoder=nn.GRU(dim,16,batch_first=True); self.head=nn.Linear(16,1)
        else:
            self.proj=nn.Linear(dim,16); self.pos=nn.Parameter(torch.zeros(1,12,16)); self.encoder=nn.TransformerEncoder(nn.TransformerEncoderLayer(16,2,32,dropout=0,batch_first=True),1); self.head=nn.Linear(16,1)
    def forward(self,x):
        if self.kind=='Transformer': h=self.encoder(self.proj(x)+self.pos)
        else: h,_=self.encoder(x)
        return self.head(h[:,-1]).squeeze(-1)

def forecasts(x,fit,cut):
    torch.set_num_threads(1); scaler=StandardScaler().fit(x[FEATURES].iloc[:fit-1]); z=scaler.transform(x[FEATURES]).astype('float32'); seq=torch.tensor(np.stack([z[i-11:i+1] for i in range(11,len(z))])); y=torch.tensor(x.target.to_numpy()[11:],dtype=torch.float32)
    a=fit-1-11; b=cut-11
    for name in ['LSTM','GRU','Transformer']:
        torch.manual_seed(19); net=SequenceNet(z.shape[1],name); opt=torch.optim.Adam(net.parameters(),lr=.003); loss=nn.BCEWithLogitsLoss()
        for _ in range(6):
            net.train()
            for ix in torch.randperm(a).split(64):
                opt.zero_grad(); l=loss(net(seq[ix]),y[ix]); l.backward(); opt.step()
        net.eval()
        with torch.no_grad(): p=torch.sigmoid(net(seq[b:])).numpy()
        yield name,p
