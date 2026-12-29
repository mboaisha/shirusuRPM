# Upstream has no tags yet, so package a git snapshot.
# When v0.1.1 or similar is tagged, drop the ^date.git part from Version and
# point Source0 at the tag.
%global commit      0e35c0d2b028170a202c93de9ff34878c651c0eb
%global shortcommit %{sub %{commit} 1 7}
%global commitdate  20261223

Name:           shirusu
Version:        0.1.0^%{commitdate}.git%{shortcommit}
Release:        1%{?dist}
Summary:        Fast, modern text editor inspired by Notepad++, themed by matugen

# Shirusu itself is MIT. The binary statically links the crates listed in
# LICENSE.dependencies.
License:        MIT
URL:            https://github.com/MezaCode/shirusu
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
# Made by .copr/Makefile with "cargo vendor --locked"
Source1:        %{name}-%{shortcommit}-vendor.tar.xz

ExclusiveArch:  x86_64 aarch64

BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  gcc
# onig_sys runs bindgen, which loads libclang
BuildRequires:  clang-devel
BuildRequires:  desktop-file-utils

# Compiled in by the onig_sys crate
Provides:       bundled(oniguruma)

Requires:       hicolor-icon-theme
# fc-match and fc-list are run to find fonts
Requires:       fontconfig
# Opened with dlopen, so RPM cannot detect them
Requires:       libwayland-client%{?_isa}
Requires:       libwayland-egl%{?_isa}
Requires:       libxkbcommon%{?_isa}
Requires:       libglvnd-egl%{?_isa}
Recommends:     libglvnd-glx%{?_isa}
Recommends:     libxkbcommon-x11%{?_isa}
Recommends:     libX11%{?_isa}
Recommends:     libX11-xcb%{?_isa}
Recommends:     libXcursor%{?_isa}
Recommends:     libXi%{?_isa}
# File dialogs, opening links, moving to trash, saving as administrator
Recommends:     xdg-desktop-portal
Recommends:     xdg-utils
Recommends:     glib2
Recommends:     polkit

%description
Shirusu is a text editor for Linux with a Notepad++ style toolbar, shortcuts
and line tools. It takes its colours, syntax highlighting included, from a
matugen palette and updates them live. It also has a Markdown viewer, folder
panel, several cursors, split view, folding and macros.

%prep
%autosetup -n %{name}-%{commit} -a 1
%cargo_prep -v vendor

%build
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies
%{cargo_vendor_manifest}

%install
# %%cargo_install would also try to install the crate sources
install -Dpm0755 target/rpm/%{name} %{buildroot}%{_bindir}/%{name}
install -Dpm0644 packaging/%{name}.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
install -Dpm0644 packaging/matugen/shirusu-colors.json \
    %{buildroot}%{_datadir}/%{name}/matugen/shirusu-colors.json
desktop-file-install --dir=%{buildroot}%{_datadir}/applications \
    packaging/%{name}.desktop

%check
# The upstream tests need a display, a GPU and particular fonts, so only
# check that the binary runs.
%{buildroot}%{_bindir}/%{name} --version

%files
%license LICENSE LICENSE.dependencies cargo-vendor.txt
%doc README.md
%{_bindir}/%{name}
%{_datadir}/%{name}/
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg

%changelog
* Mon Dec 28 2026 Mohammad H. Boaisha <mohammad.boaisha@gmail.com> - 0.1.0^20261223.git0e35c0d-1
- Initial package
