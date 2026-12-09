% EEE453 Mikrodalga Teknikleri - Donem Projesi
% Metehan Ozturk (Table 1 satir 10): f0 = 625 MHz, #5 = 105 mm, #6 = 100 mm
% Sadece ders notlarindaki formuller. MATLAB Mobile ve Octave'da calisir.
% Cikti telefon ekrani icin dar tutuldu. Grafik icin: ciz = 1
clear; clc;
ciz = 0;

%% Verilenler
er = 4.7;  d = 1.6;  tand = 0.02;  % FR4, d (mm)
sigma = 5.8e7;  mu0 = 4*pi*1e-7;   % bakir
c  = 2.99792458e8;                 % m/s
f0 = 625e6;  RL = 27;  Zp = 50;    % #4 ve port
lh = 0.200;                        % #1-#3 boyu (m)
l5 = 0.105;  l6 = 0.100;           % #5, #6 boyu (m)
f  = logspace(log10(10e6), log10(1.5e9), 2001);
w  = 2*pi*f;

%% 1) Genislikler (sentez)
Z1   = sqrt(Zp*RL);
Zhed = [50 75 35 Z1];
W = zeros(1,4);  ee = W;  Z0 = W;
fprintf('1) GENISLIKLER\n');
for k = 1:4
    A  = Zhed(k)/60*sqrt((er+1)/2) + (er-1)/(er+1)*(0.23 + 0.11/er);
    Wd = 8*exp(A)/(exp(2*A) - 2);
    B  = NaN;
    if Wd > 2
        B  = 377*pi/(2*Zhed(k)*sqrt(er));
        Wd = 2/pi*(B - 1 - log(2*B - 1) + (er-1)/(2*er)*(log(B - 1) + 0.39 - 0.61/er));
    end
    W(k) = round(Wd*d*100)/100;    % 0.01 mm
    % yuvarlanmis W ile ee ve Z0 (analiz)
    u = W(k)/d;
    ee(k) = (er+1)/2 + (er-1)/2/sqrt(1 + 12/u);
    if u <= 1
        Z0(k) = 60/sqrt(ee(k))*log(8/u + u/4);
    else
        Z0(k) = 120*pi/(sqrt(ee(k))*(u + 1.393 + 0.667*log(u + 1.444)));
    end
    fprintf('%5.2f ohm: A=%.3f B=%.3f\n', Zhed(k), A, B);
    fprintf('  W/d=%.3f W=%.2f mm\n', Wd, W(k));
    fprintf('  ee=%.3f Z0=%.2f ohm\n', ee(k), Z0(k));
end

%% 2) Dispersiyon kontrolu (Bahl-Trivedi)
% ee(f) = er - (er-ee)/(1+G), G = g(f/fp)^2
% g = 0.6+0.009*Z0, fp = Z0/(8*pi*d)  (f GHz, d cm)
fprintf('\n2) DISPERSIYON\n');
fk = [1.5 1.5 1.5 0.625];          % GHz
for k = 1:4
    fp = Z0(k)/(8*pi*d/10);
    G  = (0.6 + 0.009*Z0(k))*(fk(k)/fp)^2;
    ef = er - (er - ee(k))/(1 + G);
    fprintf('%5.2f ohm @%.3f GHz: %.3f\n', Zhed(k), fk(k), ef);
    fprintf('  degisim %%%.2f\n', 100*(ef/ee(k) - 1));
end

%% Kayipli hat modeli (her hat icin)
% alpha_d = k0*er*(ee-1)*tand/(2*sqrt(ee)*(er-1))
% alpha_c = Rs/(Z0*W),  Rs = sqrt(w*mu0/(2*sigma))
% R = 2*alpha_c*Z0, G = 2*alpha_d/Z0
% gamma = sqrt((R+jwL)(G+jwC)), Zc = sqrt((R+jwL)/(G+jwC))
gam = zeros(4, numel(f));  Zc = gam;
for k = 1:4
    ad = w/c*er*(ee(k)-1)*tand/(2*sqrt(ee(k))*(er-1));
    ac = sqrt(w*mu0/(2*sigma))/(Z0(k)*W(k)*1e-3);
    Zs = 2*ac*Z0(k) + 1j*w*Z0(k)*sqrt(ee(k))/c;
    Yp = 2*ad/Z0(k) + 1j*w*sqrt(ee(k))/(Z0(k)*c);
    gam(k,:) = sqrt(Zs.*Yp);
    Zc(k,:)  = sqrt(Zs./Yp);
end
fprintf('\n50 ohm kayip @1.5 GHz:\n');
fprintf('  %.2f dB/m\n', 8.686*real(gam(1,end)));

%% 3) #1-#3: S-parametreleri (ABCD, portlar 50 ohm)
fprintf('\n3) #1-#3 HATLAR (l=%.0f mm)\n', lh*1e3);
for k = 1:3
    Am = cosh(gam(k,:)*lh);  Dm = Am;
    Bm = Zc(k,:).*sinh(gam(k,:)*lh);
    Cm = sinh(gam(k,:)*lh)./Zc(k,:);
    den = Am + Bm/Zp + Cm*Zp + Dm;
    S11 = (Am + Bm/Zp - Cm*Zp - Dm)./den;
    S21 = 2./den;
    S12 = 2*(Am.*Dm - Bm.*Cm)./den;
    S22 = (-Am + Bm/Zp - Cm*Zp + Dm)./den;
    [s, i] = max(abs(S11));
    fprintf('#%d %d ohm (W=%.2f mm):\n', k, Zhed(k), W(k));
    fprintf('  |S11|max=%.4f @%.0f MHz\n', s, f(i)/1e6);
    fprintf('  |S21| 1.5GHz=%.2f dB\n', 20*log10(abs(S21(end))));
    fprintf('  max|S11-S22|=%.1e\n', max(abs(S11 - S22)));
    fprintf('  max|S21-S12|=%.1e\n', max(abs(S21 - S12)));
    if ciz
        figure(k);
        loglog(f/1e6, abs(S11), f/1e6, abs(S21), f/1e6, abs(S12), '--', f/1e6, abs(S22), ':');
        grid on; xlabel('f (MHz)'); ylabel('|S|');
        legend('|S11|', '|S21|', '|S12|', '|S22|');
        title(sprintf('Devre #%d (%d ohm)', k, Zhed(k)));
    end
end

%% 4) #4: ceyrek dalga trafo
lg = c/(f0*sqrt(ee(4)));
l4 = lg/4;
t  = tanh(gam(4,:)*l4);
Zin4 = Zc(4,:).*(RL + Zc(4,:).*t)./(Zc(4,:) + RL*t);
G4   = abs((Zin4 - Zp)./(Zin4 + Zp));
SWR  = (1 + G4)./(1 - G4);
bant = f(SWR < 1.5);
fprintf('\n4) #4 TRAFO (f0=625 MHz)\n');
fprintf('  Z1=%.2f ohm W=%.2f mm\n', Z1, W(4));
fprintf('  lambda_g=%.1f mm\n', lg*1e3);
fprintf('  l=lambda_g/4=%.2f mm\n', l4*1e3);
fprintf('  trafosuz SWR=%.2f\n', Zp/RL);
fprintf('  SWR(625 MHz)=%.3f\n', interp1(f, SWR, f0));
fprintf('  SWR<1.5: %.0f-%.0f MHz\n', min(bant)/1e6, max(bant)/1e6);
if ciz
    figure(4); plot(f/1e6, SWR); grid on;
    xlabel('f (MHz)'); ylabel('SWR'); title('Devre #4');
end

%% 5) #5 kisa devre, #6 acik devre (50 ohm hat)
Zin5 = Zc(1,:).*tanh(gam(1,:)*l5);
Zin6 = Zc(1,:)./tanh(gam(1,:)*l6);
fn5 = (1:4)*c/(4*l5*sqrt(ee(1)))/1e6;
fn6 = (1:4)*c/(4*l6*sqrt(ee(1)))/1e6;
L = {'#5 KISA DEVRE', '#6 ACIK DEVRE'};
Zs = {Zin5, Zin6};  fn = {fn5, fn6};  ll = [l5 l6];
for k = 1:2
    m  = abs(Zs{k});
    tp = find(m(2:end-1) > m(1:end-2) & m(2:end-1) > m(3:end)) + 1;
    cu = find(m(2:end-1) < m(1:end-2) & m(2:end-1) < m(3:end)) + 1;
    fprintf('\n%d) %s (%.0f mm)\n', k+4, L{k}, ll(k)*1e3);
    fprintf('  fn=n*c/(4l*sqrt(ee)):\n');
    fprintf('  %s MHz\n', mat2str(round(fn{k})));
    fprintf('  |Zin| tepe:  %s MHz\n', mat2str(round(f(tp)/1e6*10)/10));
    fprintf('  |Zin| cukur: %s MHz\n', mat2str(round(f(cu)/1e6*10)/10));
    fprintf('  |Zin| max=%.0f ohm\n', max(m));
    fprintf('  10 MHz: |Zin|=%.2f ohm\n', m(1));
    fprintf('  10 MHz faz=%.1f derece\n', angle(Zs{k}(1))*180/pi);
    if ciz
        figure(4+k);
        subplot(2,1,1); semilogy(f/1e6, m); grid on; ylabel('|Zin| (ohm)'); title(L{k});
        subplot(2,1,2); plot(f/1e6, angle(Zs{k})*180/pi); grid on;
        ylabel('Faz (derece)'); xlabel('f (MHz)');
    end
end

%% 7) Toprak teli etkisi (sadece #4 ve #5)
% #4'te direncin, #5'te kisa devrenin topraga baglandigi kisa tel
% seri enduktans gibi davranir ve frekansi asagi kaydirabilir.
% Gercek deger olcumden once bilinmez; birkac ornek L denenir.
% Olcum gelince en iyi uyan L secilip buraya yazilabilir.
% Ders formulu: Zin = Zc(ZL+Zc*tanh(gl))/(Zc+ZL*tanh(gl)), ZL = R + jwL
fprintf('\n7) TOPRAK TELI (#4, #5)\n');

% #4: yuk toprak baglantisinda seri L -> ZL = 27 + jwL
Lt = [0 2 5 10 15 20]*1e-9;
fprintf('#4: ZL = 27 + jwL\n');
fprintf('  L(nH) SWR@625  min SWR @f\n');
k1 = f < 1e9;
for L = Lt
    ZL = RL + 1j*w*L;
    Zi = Zc(4,:).*(ZL + Zc(4,:).*t)./(Zc(4,:) + ZL.*t);
    Gi = abs((Zi - Zp)./(Zi + Zp));
    Si = (1 + Gi)./(1 - Gi);
    [sm, i] = min(Si(k1));
    fprintf('  %4.0f  %6.3f  %5.3f @%3.0f MHz\n', L*1e9, interp1(f, Si, f0), sm, f(i)/1e6);
end

% #5: kisa devre telinde seri L -> ZL = jwL
fprintf('#5: ZL = jwL (kisa devre teli)\n');
fprintf('  L(nH)  1. tepe   |Zin|max\n');
t5 = tanh(gam(1,:)*l5);
for L = Lt
    ZL = 1j*w*L;
    Zi = abs(Zc(1,:).*(ZL + Zc(1,:).*t5)./(Zc(1,:) + ZL.*t5));
    tp = find(Zi(2:end-1) > Zi(1:end-2) & Zi(2:end-1) > Zi(3:end)) + 1;
    fprintf('  %4.0f  %4.0f MHz  %5.0f ohm\n', L*1e9, f(tp(1))/1e6, Zi(tp(1)));
end

fprintf('Sonuc: toprak baglantisi kisa ve genis\n');
fprintf('olmali (bakir bant kenardan dolanmali).\n');
