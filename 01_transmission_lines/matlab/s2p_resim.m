% s2p_resim.m - Klasordeki butun .s2p dosyalarini grafige cevirir.
% Kullanim: MATLAB'da s2p dosyalarinin oldugu klasore gec (cd) ve calistir.
% Her dosya icin <ad>_grafik.png kaydedilir. RF Toolbox gerekmez.
%  - 2 portlu olcum (hatlar): S11, S21, S12, S22 (dB) + Smith (S11, S22)
%  - 1 portlu olcum (S21 ~ 0): S11 (dB), |Zin| ve faz, Smith (S11)
clear; clc; close all;
klasor = pwd;                       % baska klasor icin: klasor = 'C:\...';
fmin = 10e6;  fmax = 1.5e9;         % gosterilecek bant

dosyalar = dir(fullfile(klasor, '*.s2p'));
if isempty(dosyalar)
    error('Bu klasorde .s2p dosyasi yok: %s', klasor);
end

for k = 1:numel(dosyalar)
    ad = dosyalar(k).name;
    [~, kok] = fileparts(ad);

    %% Touchstone oku
    fid = fopen(fullfile(klasor, ad), 'r');
    birim = 1e9;  bicim = 'MA';  R0 = 50;  veri = [];
    while true
        s = fgetl(fid);
        if ~ischar(s), break; end
        s = strtrim(s);
        if isempty(s) || s(1) == '!', continue; end
        if s(1) == '#'
            p = upper(strsplit(strtrim(s(2:end))));
            for i = 1:numel(p)
                switch p{i}
                    case 'HZ',  birim = 1;
                    case 'KHZ', birim = 1e3;
                    case 'MHZ', birim = 1e6;
                    case 'GHZ', birim = 1e9;
                    case {'RI', 'MA', 'DB'}, bicim = p{i};
                    case 'R',   R0 = str2double(p{i+1});
                end
            end
            continue;
        end
        s = strtok(s, '!');                       % satir sonu yorumu
        veri = [veri; sscanf(s, '%f')'];          %#ok<AGROW>
    end
    fclose(fid);

    f = veri(:,1)*birim;
    S = zeros(numel(f), 4);                       % S11 S21 S12 S22
    for j = 1:4
        a = veri(:, 2*j);  b = veri(:, 2*j+1);
        switch bicim
            case 'RI', S(:,j) = a + 1j*b;
            case 'MA', S(:,j) = a.*exp(1j*b*pi/180);
            case 'DB', S(:,j) = 10.^(a/20).*exp(1j*b*pi/180);
        end
    end
    m = f >= fmin & f <= fmax;
    fm = f(m)/1e6;  S = S(m,:);
    ikiport = max(abs(S(:,2))) > 0.01;
    dB = 20*log10(abs(S) + 1e-12);

    %% Ciz
    fig = figure('Position', [50 50 1200 450], 'Color', 'w');
    if ikiport
        subplot(1,2,1);
        semilogx(fm, dB(:,1), 'b', fm, dB(:,4), 'r--', fm, dB(:,2), 'k', fm, dB(:,3), 'g--', 'LineWidth', 1.2);
        grid on; xlim([fmin fmax]/1e6); xlabel('f (MHz)'); ylabel('dB');
        legend('S11', 'S22', 'S21', 'S12', 'Location', 'southwest');
        title([strrep(kok, '_', ' ') ': S-parametreleri']);
        [mx, i] = max(dB(:,1));
        fprintf('%s: S11 max %.1f dB @ %.0f MHz, S21 @ %.0f MHz = %.2f dB\n', ...
            ad, mx, fm(i), fm(end), dB(end,2));
    else
        Z = R0*(1 + S(:,1))./(1 - S(:,1));
        subplot(2,2,1);
        plot(fm, dB(:,1), 'b', 'LineWidth', 1.2); grid on; xlim([fmin fmax]/1e6);
        ylabel('S11 (dB)'); title([strrep(kok, '_', ' ') ': S11']);
        subplot(2,2,3);
        yyaxis left;  semilogy(fm, abs(Z), 'LineWidth', 1.2); ylabel('|Zin| (ohm)');
        yyaxis right; plot(fm, angle(Z)*180/pi, 'LineWidth', 1); ylabel('faz (derece)');
        grid on; xlim([fmin fmax]/1e6); xlabel('f (MHz)');
        swr = (1 + abs(S(:,1)))./(1 - abs(S(:,1)));
        [sm, i] = min(swr);
        fprintf('%s: 10 MHz Zin = %.1f%+.1fj ohm, min SWR %.2f @ %.0f MHz\n', ...
            ad, real(Z(1)), imag(Z(1)), sm, fm(i));
    end

    % Smith chart (toolbox gerekmez)
    subplot(1,2,2); hold on; axis equal; axis off;
    q = linspace(0, 2*pi, 300);  gri = [0.8 0.8 0.8];
    for r = [0 0.2 0.5 1 2 5]
        plot(r/(1+r) + cos(q)/(1+r), sin(q)/(1+r), 'Color', gri);
    end
    for x = [0.2 0.5 1 2 5 -0.2 -0.5 -1 -2 -5]
        p = 1 + 1j/x + exp(1j*q)/abs(x);
        p(abs(p) > 1.001) = NaN;
        plot(real(p), imag(p), 'Color', gri);
    end
    plot([-1 1], [0 0], 'Color', gri);
    plot(real(S(:,1)), imag(S(:,1)), 'b', 'LineWidth', 1.2);
    if ikiport
        plot(real(S(:,4)), imag(S(:,4)), 'r--', 'LineWidth', 1);
    end
    plot(real(S(1,1)), imag(S(1,1)), 'go', 'MarkerFaceColor', 'g');
    text(-1.15, 0, 'K.D.'); text(1.03, 0, 'A.D.');
    if ikiport
        title('Smith: S11 (mavi), S22 (kirmizi), yesil = baslangic');
    else
        title('Smith: S11, yesil = baslangic');
    end

    saveas(fig, fullfile(klasor, [kok '_grafik.png']));
    close(fig);
end
fprintf('%d dosya islendi, PNG''ler ayni klasorde (_grafik.png).\n', numel(dosyalar));
