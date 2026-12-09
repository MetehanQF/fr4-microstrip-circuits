% EEE453 Mikrodalga Teknikleri - Donem Projesi
% Devre #4: ceyrek dalga trafo, 27 ohm -> 50 ohm, f0 = 625 MHz
% Metehan Ozturk (Table 1 satir 10). Sadece ders notlarindaki formuller.
% MATLAB Mobile ve Octave'da calisir. Grafik icin: ciz = 1
clear; clc;
ciz = 0;

%% Verilenler
er = 4.7;  d = 1.6;  tand = 0.02;  % FR4, d (mm)
sigma = 5.8e7;  mu0 = 4*pi*1e-7;   % bakir
c  = 2.99792458e8;                 % m/s
Zp = 50;                           % port empedansi
f  = logspace(log10(10e6), log10(1.5e9), 2001);
w  = 2*pi*f;
f0 = 625e6;  RL = 27;
Zh = sqrt(Zp*RL);                  % trafo empedansi Z1
fk = 0.625;                        % dispersiyon kontrol frekansi (GHz)

%% 1) Genislik (sentez)
A  = Zh/60*sqrt((er+1)/2) + (er-1)/(er+1)*(0.23 + 0.11/er);
Wd = 8*exp(A)/(exp(2*A) - 2);
B  = NaN;
if Wd > 2
    B  = 377*pi/(2*Zh*sqrt(er));
    Wd = 2/pi*(B - 1 - log(2*B - 1) + (er-1)/(2*er)*(log(B - 1) + 0.39 - 0.61/er));
end
W = round(Wd*d*100)/100;           % 0.01 mm
% yuvarlanmis W ile ee ve Z0 (analiz)
u  = W/d;
ee = (er+1)/2 + (er-1)/2/sqrt(1 + 12/u);
if u <= 1
    Z0 = 60/sqrt(ee)*log(8/u + u/4);
else
    Z0 = 120*pi/(sqrt(ee)*(u + 1.393 + 0.667*log(u + 1.444)));
end
fprintf('1) GENISLIK\n');
fprintf('%5.2f ohm: A=%.3f B=%.3f\n', Zh, A, B);
fprintf('  W/d=%.3f W=%.2f mm\n', Wd, W);
fprintf('  ee=%.3f Z0=%.2f ohm\n', ee, Z0);

%% 2) Dispersiyon kontrolu (Bahl-Trivedi)
% ee(f) = er - (er-ee)/(1+G), G = g(f/fp)^2
% g = 0.6+0.009*Z0, fp = Z0/(8*pi*d)  (f GHz, d cm)
fp = Z0/(8*pi*d/10);
G  = (0.6 + 0.009*Z0)*(fk/fp)^2;
ef = er - (er - ee)/(1 + G);
fprintf('\n2) DISPERSIYON @%.3f GHz\n', fk);
fprintf('  ee=%.3f, degisim %%%.2f\n', ef, 100*(ef/ee - 1));

%% Kayipli hat modeli
% alpha_d = k0*er*(ee-1)*tand/(2*sqrt(ee)*(er-1))
% alpha_c = Rs/(Z0*W),  Rs = sqrt(w*mu0/(2*sigma))
% R = 2*alpha_c*Z0, G = 2*alpha_d/Z0
% gamma = sqrt((R+jwL)(G+jwC)), Zc = sqrt((R+jwL)/(G+jwC))
ad  = w/c*er*(ee-1)*tand/(2*sqrt(ee)*(er-1));
ac  = sqrt(w*mu0/(2*sigma))/(Z0*W*1e-3);
Zs  = 2*ac*Z0 + 1j*w*Z0*sqrt(ee)/c;
Yp  = 2*ad/Z0 + 1j*w*sqrt(ee)/(Z0*c);
gam = sqrt(Zs.*Yp);
Zc  = sqrt(Zs./Yp);
fprintf('  kayip @1.5 GHz: %.2f dB/m\n', 8.686*real(gam(end)));

%% 3) Boy ve SWR
lg = c/(f0*sqrt(ee));
l  = lg/4;
t  = tanh(gam*l);
Zin = Zc.*(RL + Zc.*t)./(Zc + RL*t);
Gm  = abs((Zin - Zp)./(Zin + Zp));
SWR = (1 + Gm)./(1 - Gm);
bant = f(SWR < 1.5);
fprintf('\n3) TRAFO (f0=625 MHz)\n');
fprintf('  Z1=sqrt(50*27)=%.2f ohm\n', Zh);
fprintf('  lambda_g=%.1f mm\n', lg*1e3);
fprintf('  l=lambda_g/4=%.2f mm\n', l*1e3);
fprintf('  trafosuz SWR=%.2f\n', Zp/RL);
fprintf('  SWR(625 MHz)=%.3f\n', interp1(f, SWR, f0));
fprintf('  SWR<1.5: %.0f-%.0f MHz\n', min(bant)/1e6, max(bant)/1e6);

%% 4) Toprak teli etkisi: ZL = 27 + jwL
% Direncin topraga baglandigi kisa tel seri enduktans gibi davranir
% ve uyum frekansini asagi kaydirir. Gercek L olcumden once bilinmez;
% olcum gelince en iyi uyan L secilir.
Lt = [0 2 5 10 15 20]*1e-9;
fprintf('\n4) TOPRAK TELI: ZL = 27 + jwL\n');
fprintf('  L(nH) SWR@625  min SWR @f\n');
k1 = f < 1e9;
for L = Lt
    ZL = RL + 1j*w*L;
    Zi = Zc.*(ZL + Zc.*t)./(Zc + ZL.*t);
    Gi = abs((Zi - Zp)./(Zi + Zp));
    Si = (1 + Gi)./(1 - Gi);
    [sm, i] = min(Si(k1));
    fprintf('  %4.0f  %6.3f  %5.3f @%3.0f MHz\n', L*1e9, interp1(f, Si, f0), sm, f(i)/1e6);
end
fprintf('Toprak baglantisi kisa ve genis olmali.\n');
if ciz
    plot(f/1e6, SWR); grid on; xlabel('f (MHz)'); ylabel('SWR');
    title('Devre #4: ceyrek dalga trafo');
end
