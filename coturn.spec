Name:		coturn
Version:	4.19.2
Release:	1
Summary:	TURN and STUN server
License:	BSD-3-Clause AND MIT
Group:		System/Servers
URL:		https://github.com/coturn/coturn
Source0:	https://github.com/coturn/coturn/archive/refs/tags/%{version}.tar.gz#/coturn-%{version}.tar.gz
Source1:	coturn.service
Source2:	turnserver.conf
Source3:	coturn.tmpfiles
Patch0:		coturn-systemd-userdb.patch

BuildSystem:	cmake
BuildOption:	-DBUILD_SHARED_LIBS=OFF -DBUILD_TESTING=OFF
BuildRequires:	pkgconfig(libssl)
BuildRequires:	pkgconfig(libevent)
BuildRequires:	pkgconfig(libevent_openssl)
BuildRequires:	pkgconfig(libevent_pthreads)
BuildRequires:	pkgconfig(libmicrohttpd)
BuildRequires:	pkgconfig(sqlite3)
BuildRequires:	pkgconfig(libpq)
BuildRequires:	pkgconfig(libmariadb)
BuildRequires:	pkgconfig(hiredis)
BuildRequires:	pkgconfig(libsystemd)

%description
Coturn is a TURN and STUN server for NAT traversal of WebRTC and VoIP
media. This build can store users in SQLite, PostgreSQL, MariaDB or
Redis, and it exposes Prometheus metrics.

The service is installed disabled. Its configuration uses a static
auth secret and refuses to relay into local or documentation networks.
Replace that secret before starting it. jitsi-meet-setup --turn writes
the secret shared with Prosody. Relay ports are UDP 49152-65535.

%prep
%autosetup -p1 -n %{name}-%{version}

%install -a
# CMake drops documentation, a sample and the manual under /usr, and it
# installs example private keys plus the static libraries linked into
# the binaries. Keep the programs, the database schemas and one config.
rm -rf %{buildroot}/usr/doc \
	%{buildroot}%{_docdir}/turnserver \
	%{buildroot}/usr/etc \
	%{buildroot}%{_includedir} \
	%{buildroot}%{_libdir}/cmake \
	%{buildroot}%{_datadir}/examples
rm -f %{buildroot}%{_libdir}/libturn* \
	%{buildroot}%{_sysconfdir}/turnserver.conf.default
if [ -d %{buildroot}/usr/man ]; then
	mkdir -p %{buildroot}%{_mandir}
	cp -a %{buildroot}/usr/man/. %{buildroot}%{_mandir}/
	rm -rf %{buildroot}/usr/man
fi
ln -sf turnutils.1 %{buildroot}%{_mandir}/man1/turnutils_rfc5769check.1
mkdir -p %{buildroot}%{_localstatedir}/lib/coturn
# Upstream ships these with a shebang and mode 0644.
chmod 0755 \
	%{buildroot}%{_datadir}/turnserver/schema.mongo.sh \
	%{buildroot}%{_datadir}/turnserver/testmongosetup.sh \
	%{buildroot}%{_datadir}/turnserver/testredisdbsetup.sh
install -D -m 0640 %{SOURCE2} %{buildroot}%{_sysconfdir}/coturn/turnserver.conf
install -D -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/coturn.service
install -D -m 0644 %{SOURCE3} %{buildroot}%{_tmpfilesdir}/coturn.conf
mkdir -p %{buildroot}%{_sysusersdir}
cat > %{buildroot}%{_sysusersdir}/coturn.conf << EOF
u turnserver - "Coturn TURN server" /var/lib/coturn %{_sbindir}/nologin
EOF

%files
%license LICENSE
%doc README.md README.turnserver README.turnadmin README.turnutils
%dir %{_sysconfdir}/coturn
# tmpfiles sets the group to turnserver after sysusers creates it.
%config(noreplace) %attr(0640,root,root) %verify(not group) %{_sysconfdir}/coturn/turnserver.conf
%{_bindir}/turnserver
%{_bindir}/turnadmin
%{_bindir}/turnutils_*
%{_mandir}/man1/*
%{_datadir}/turnserver
%{_unitdir}/coturn.service
%{_sysusersdir}/coturn.conf
%{_tmpfilesdir}/coturn.conf
%dir %attr(0750,root,root) %verify(not user group mode) %{_localstatedir}/lib/coturn
