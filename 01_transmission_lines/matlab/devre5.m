% EEE453 Mikrodalga Teknikleri - Donem Projesi
% Devre #5: kisa devre sonlu 50 ohm hat, l = 105 mm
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
Zh = 50;  l = 0.105;              % hedef Z0, hat boyu (m)
fk = 1.5;                          % dispersiyon kontrol frekansi (GHz)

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

%% 3) Giris empedansi (ZL = 0)
Zin = Zc.*tanh(gam*l);
m   = abs(Zin);
fn  = (1:4)*c/(4*l*sqrt(ee))/1e6;
tp  = find(m(2:end-1) > m(1:end-2) & m(2:end-1) > m(3:end)) + 1;
cu  = find(m(2:end-1) < m(1:end-2) & m(2:end-1) < m(3:end)) + 1;
fprintf('\n3) KISA DEVRE (%.0f mm)\n', l*1e3);
fprintf('  fn=n*c/(4l*sqrt(ee)):\n');
fprintf('  %s MHz\n', mat2str(round(fn)));
fprintf('  |Zin| tepe:  %s MHz\n', mat2str(round(f(tp)/1e6*10)/10));
fprintf('  |Zin| cukur: %s MHz\n', mat2str(round(f(cu)/1e6*10)/10));
fprintf('  |Zin| max=%.0f ohm\n', max(m));
fprintf('  10 MHz: |Zin|=%.2f ohm\n', m(1));
fprintf('  10 MHz faz=%.1f derece\n', angle(Zin(1))*180/pi);

%% 4) Toprak teli etkisi: ZL = jwL
% Kisa devreyi yapan kisa tel seri enduktans gibi davranir ve
% rezonansi asagi kaydirir. Gercek L olcumden once bilinmez.
Lt = [0 2 5 10 15 20]*1e-9;
fprintf('\n4) TOPRAK TELI: ZL = jwL\n');
fprintf('  L(nH)  1. tepe   |Zin|max\n');
t5 = tanh(gam*l);
for L = Lt
    ZL = 1j*w*L;
    Zi = abs(Zc.*(ZL + Zc.*t5)./(Zc + ZL.*t5));
    p  = find(Zi(2:end-1) > Zi(1:end-2) & Zi(2:end-1) > Zi(3:end)) + 1;
    fprintf('  %4.0f  %4.0f MHz  %5.0f ohm\n', L*1e9, f(p(1))/1e6, Zi(p(1)));
end
fprintf('Toprak baglantisi kisa ve genis olmali.\n');
if ciz
    subplot(2,1,1); semilogy(f/1e6, m); grid on; ylabel('|Zin| (ohm)');
    title('Devre #5: kisa devre hat');
    subplot(2,1,2); plot(f/1e6, angle(Zin)*180/pi); grid on;
    ylabel('Faz (derece)'); xlabel('f (MHz)');
end
