from flask import Flask, request, Response
import grpc
import chat_pb2
import chat_pb2_grpc
import json

app = Flask(__name__)

channel = grpc.insecure_channel('localhost:50051')
stub = chat_pb2_grpc.ChatServiceStub(channel)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>gRPC React Chat</title>
    
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    fontFamily: { sans: ['Inter', 'system-ui', 'sans-serif'] },
                    colors: {
                        waLightBg: '#efeae2',
                        waDarkBg: '#0b141a',
                        waSentLight: '#d9fdd3',
                        waSentDark: '#005c4b',
                        waRecvLight: '#ffffff',
                        waRecvDark: '#202c33',
                        waIconLight: '#54656f',
                        waIconDark: '#aebac1',
                        waTextLight: '#111b21',
                        waTextDark: '#e9edef',
                        waSubTextLight: '#667781',
                        waSubTextDark: '#8696a0',
                        waPanelLight: '#f0f2f5',
                        waPanelDark: '#202c33',
                        waSearchLight: '#f0f2f5',
                        waSearchDark: '#202c33',
                        waBorderLight: '#d1d7db',
                        waBorderDark: '#222d34'
                    }
                }
            }
        }
    </script>

    <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>

    <style>
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: rgba(0,0,0,0.2); border-radius: 4px; }
        .dark ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.2); }
        body { margin: 0; padding: 0; overflow: hidden; background-color: #0f172a; }

        /* WhatsApp Style SVG Background Pattern */
        .wa-bg {
            background-color: #efeae2;
            background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23000000' fill-opacity='0.06'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
        }
        .dark .wa-bg {
            background-color: #0b141a;
            background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.03'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
        }
    </style>
</head>
<body>
    <div id="root"></div>

    <script type="text/babel">
        const { useState, useEffect, useRef, useMemo } = React;

        // --- Reusable SVG Icons ---
        const Icons = {
            Search: () => <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>,
            Plus: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>,
            Menu: () => <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>,
            Moon: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>,
            Sun: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>,
            Send: () => <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>,
            Smile: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M8 14s1.5 2 4 2 4-2 4-2"></path><line x1="9" y1="9" x2="9.01" y2="9"></line><line x1="15" y1="9" x2="15.01" y2="9"></line></svg>,
            User: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>,
            Bell: () => <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path><path d="M13.73 21a2 2 0 0 1-3.46 0"></path></svg>,
            X: () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>,
            Computer: () => <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1" strokeLinecap="round" strokeLinejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>,
            DoubleCheck: ({ isBlue }) => (
                <svg viewBox="0 0 18 18" width="16" height="16" className={`inline-block ml-0.5 ${isBlue ? 'text-[#34B7F1] dark:text-[#53bdeb]' : 'text-waIconLight dark:text-waIconDark'}`}>
                    <path fill="currentColor" d="M17.394 5.035l-8.204 9.17-2.903-3.036-.933.955 3.847 4.025 9.135-10.207-.942-.907zm-4.706 0l-4.524 5.06-1.285-1.343-.933.954 2.228 2.33 5.466-6.108-.952-.893z" />
                </svg>
            )
        };

        const EXTENDED_EMOJIS = [
            '😀','😃','😄','😁','😆','😅','😂','🤣','🥲','☺️','😊','😇','🙂','🙃','😉',
            '😌','😍','🥰','😘','😗','😙','😚','😋','😛','😝','😜','🤪','🤨','🧐','🤓',
            '😎','🥸','🤩','🥳','😏','😒','😞','😔','😟','😕','🙁','☹️','😣','😖','😫',
            '😩','🥺','😢','😭','😤','😠','😡','🤬','🤯','😳','🥵','🥶','😱','😨','😰',
            '👍','👎','👏','🙌','👐','🤲','🤝','🙏','✍️','💅','🤳','💪','🦾','🦵','🦿',
            '❤️','🧡','💛','💚','💙','💜','🖤','🤍','🤎','💔','❤️‍🔥','❤️‍🩹','❣️','💕','💞'
        ];

        // WhatsApp Chat Bubble Tail SVG
        const Tail = ({ isMe }) => (
            <svg viewBox="0 0 8 13" width="8" height="13" className={`absolute top-0 ${isMe ? '-right-[8px] text-waSentLight dark:text-waSentDark' : '-left-[8px] text-waRecvLight dark:text-waRecvDark'} fill-current drop-shadow-sm`}>
                {isMe ? (
                    <path d="M5.188 1H0v11.193l6.467-8.625C7.526 2.156 6.958 1 5.188 1z" />
                ) : (
                    <path d="M2.812 1H8v11.193L1.533 3.568C.474 2.156 1.042 1 2.812 1z" />
                )}
            </svg>
        );

        // --- Components ---

        const WelcomeScreen = ({ setUsername, setIsJoined }) => {
            const [input, setInput] = useState('');

            const handleJoin = (e) => {
                e.preventDefault();
                if (input.trim()) {
                    setUsername(input.trim());
                    setIsJoined(true);
                }
            };

            return (
                <div className="flex items-center justify-center h-screen w-full wa-bg">
                    <div className="bg-white dark:bg-waPanelDark p-8 rounded-2xl shadow-xl w-full max-w-sm text-center border border-waBorderLight dark:border-waBorderDark">
                        <div className="w-16 h-16 bg-[#00a884] rounded-full flex items-center justify-center mx-auto mb-4 text-white shadow-lg">
                            <Icons.User />
                        </div>
                        <h1 className="text-2xl font-bold text-waTextLight dark:text-waTextDark mb-2">Welcome to Web Chat</h1>
                        <p className="text-sm text-waSubTextLight dark:text-waSubTextDark mb-6">Enter a username to join the global stream.</p>
                        <form onSubmit={handleJoin} className="flex flex-col space-y-4">
                            <input 
                                type="text" 
                                value={input}
                                onChange={(e) => setInput(e.target.value)}
                                placeholder="e.g. Honey"
                                className="w-full px-4 py-3 bg-waSearchLight dark:bg-[#2a3942] rounded-xl text-waTextLight dark:text-waTextDark focus:outline-none focus:ring-2 focus:ring-[#00a884] placeholder-waSubTextLight dark:placeholder-waSubTextDark"
                                autoFocus
                            />
                            <button 
                                type="submit"
                                disabled={!input.trim()}
                                className="w-full bg-[#00a884] hover:bg-[#008f6f] disabled:bg-gray-300 disabled:dark:bg-gray-700 text-white font-medium py-3 rounded-xl transition-colors"
                            >
                                Join Chat
                            </button>
                        </form>
                    </div>
                </div>
            );
        };

        const MessageBubble = ({ msg, isMe }) => {
            const timeString = new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            
            return (
                <div className={`flex w-full ${isMe ? 'justify-end' : 'justify-start'} mb-[4px] relative`}>
                    {/* Shadow specifically added to distinct the bubbles from the background in light mode */}
                    <div className={`relative max-w-[85%] md:max-w-[65%] px-2.5 pt-1.5 pb-1 text-[15px] shadow-[0_1px_0.5px_rgba(11,20,26,.13)] dark:shadow-sm rounded-lg ${
                        isMe 
                            ? 'bg-waSentLight dark:bg-waSentDark text-waTextLight dark:text-waTextDark rounded-tr-none' 
                            : 'bg-waRecvLight dark:bg-waRecvDark text-waTextLight dark:text-waTextDark rounded-tl-none'
                    }`}>
                        
                        <Tail isMe={isMe} />
                        
                        <div className="flex flex-col min-w-[70px]">
                            <span className="leading-relaxed whitespace-pre-wrap break-words">
                                {msg.content}
                            </span>
                            
                            <div className="flex items-center justify-end space-x-1 mt-0.5 text-[11px] text-waSubTextLight dark:text-waSubTextDark select-none">
                                <span>{timeString}</span>
                                {isMe && <Icons.DoubleCheck isBlue={msg.read} />}
                            </div>
                        </div>
                    </div>
                </div>
            );
        };

        const Sidebar = ({ username, showSidebar, activeProfiles, activeChat, setActiveChat, setManualChats, unreadCounts }) => {
            
            const handleNewChat = () => {
                const name = prompt("Enter the exact username to start a chat:");
                if (name && name.trim() && name.trim() !== username) {
                    const cleanName = name.trim();
                    setManualChats(prev => prev.includes(cleanName) ? prev : [...prev, cleanName]);
                    setActiveChat(cleanName);
                }
            };

            return (
                <div className={`${showSidebar ? 'flex' : 'hidden'} md:flex flex-col w-full md:w-[350px] border-r border-waBorderLight dark:border-waBorderDark bg-white dark:bg-[#111b21] h-full absolute md:relative z-20 transition-all shadow-xl md:shadow-none shrink-0`}>
                    
                    <div className="p-3 bg-waPanelLight dark:bg-waPanelDark flex items-center justify-between">
                        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-gray-700 to-gray-900 dark:from-gray-600 dark:to-gray-800 flex items-center justify-center text-white font-bold uppercase shrink-0">
                            {username.charAt(0)}
                        </div>
                        <div className="flex items-center space-x-4 text-waIconLight dark:text-waIconDark">
                            <button onClick={handleNewChat} className="hover:text-waTextLight dark:hover:text-waTextDark transition-colors" title="New Chat">
                                <Icons.Plus />
                            </button>
                            <button className="hover:text-waTextLight dark:hover:text-waTextDark transition-colors">
                                <Icons.Menu />
                            </button>
                        </div>
                    </div>

                    <div className="p-2 border-b border-waBorderLight dark:border-waBorderDark bg-white dark:bg-[#111b21]">
                        <div className="relative bg-waSearchLight dark:bg-waSearchDark rounded-lg flex items-center px-3 py-1.5">
                            <span className="text-waIconLight dark:text-waIconDark"><Icons.Search /></span>
                            <input type="text" placeholder="Search or start new chat" className="w-full bg-transparent border-none focus:ring-0 text-sm text-waTextLight dark:text-waTextDark ml-3 outline-none placeholder-waSubTextLight dark:placeholder-waSubTextDark" />
                        </div>
                    </div>
                    
                    <div className="overflow-y-auto flex-1 bg-white dark:bg-[#111b21]">
                        {activeProfiles.length === 0 && (
                            <div className="flex flex-col items-center justify-center h-full text-center p-4">
                                <p className="text-sm text-waSubTextLight dark:text-waSubTextDark">No chats yet.<br/>Click the '+' icon to connect.</p>
                            </div>
                        )}
                        {activeProfiles.map(profile => {
                            const unread = unreadCounts[profile.username] || 0;
                            return (
                                <div 
                                    key={profile.username} 
                                    onClick={() => setActiveChat(profile.username)}
                                    className={`flex items-center p-3 cursor-pointer transition-colors border-b border-waBorderLight dark:border-waBorderDark/50 ${activeChat === profile.username ? 'bg-waPanelLight dark:bg-[#2a3942]' : 'hover:bg-[#f5f6f6] dark:hover:bg-waPanelDark'}`}
                                >
                                    <div className="w-12 h-12 rounded-full bg-gradient-to-tr from-[#00a884] to-[#008f6f] text-white flex items-center justify-center font-bold mr-3 shrink-0 text-lg uppercase">
                                        {profile.username.charAt(0)}
                                    </div>
                                    <div className="flex-1 overflow-hidden">
                                        <div className="flex justify-between items-center mb-0.5">
                                            <h4 className="font-medium text-waTextLight dark:text-waTextDark text-base truncate">{profile.username}</h4>
                                        </div>
                                        <div className="flex justify-between items-center w-full">
                                            <p className={`text-sm truncate pr-2 ${unread > 0 ? 'text-waTextLight dark:text-waTextDark font-semibold' : 'text-waSubTextLight dark:text-waSubTextDark'}`}>
                                                {profile.latestMsg === '__PRESENCE__' ? 'Online' : profile.latestMsg}
                                            </p>
                                            {unread > 0 && (
                                                <div className="bg-[#25d366] flex items-center justify-center space-x-1 text-white px-2 py-0.5 rounded-full shrink-0 shadow-sm">
                                                    <span className="text-[11px] font-bold leading-none">{unread}</span>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                </div>
            );
        };

        const ChatArea = ({ messages, username, inputText, setInputText, sendMessage, messagesEndRef, darkMode, setDarkMode, toggleSidebar, activeChat, setActiveChat }) => {
            const [showEmojis, setShowEmojis] = useState(false);

            useEffect(() => {
                const handleClickOutside = (e) => {
                    if (!e.target.closest('.emoji-container')) {
                        setShowEmojis(false);
                    }
                };
                document.addEventListener('mousedown', handleClickOutside);
                return () => document.removeEventListener('mousedown', handleClickOutside);
            }, []);

            // DEFAULT SCREEN (WhatsApp Web Style)
            if (!activeChat) {
                return (
                    <div className="flex-1 hidden md:flex flex-col h-full bg-waPanelLight dark:bg-[#222e35] items-center justify-center relative transition-colors duration-300 border-l border-waBorderLight dark:border-waBorderDark">
                        <div className="absolute top-4 right-4">
                            <button onClick={() => setDarkMode(!darkMode)} className="p-2 text-waIconLight dark:text-waIconDark hover:bg-gray-200 dark:hover:bg-gray-800 rounded-full transition-colors" title="Toggle Theme">
                                {darkMode ? <Icons.Sun /> : <Icons.Moon />}
                            </button>
                        </div>

                        <div className="w-80 max-w-full text-center z-10 flex flex-col items-center">
                            <div className="text-waIconLight dark:text-waSubTextDark mb-6">
                                <Icons.Computer />
                            </div>
                            <h2 className="text-3xl font-light text-waTextLight dark:text-waTextDark mb-4">gRPC Web</h2>
                            <p className="text-sm text-waSubTextLight dark:text-waSubTextDark leading-relaxed mb-8">Send and receive messages across the stream.<br/>Select a chat from the sidebar to start messaging.</p>
                            <div className="px-4 py-2 bg-white dark:bg-gray-800 rounded-full text-xs text-waSubTextLight dark:text-waSubTextDark flex items-center shadow-sm">
                                <span className="w-2 h-2 rounded-full bg-[#00a884] mr-2"></span> Connected
                            </div>
                        </div>
                    </div>
                );
            }

            return (
                <div className="flex-1 flex flex-col h-full wa-bg relative transition-colors duration-300 border-l border-waBorderLight dark:border-waBorderDark">
                    
                    {/* Header */}
                    <div className="h-16 flex items-center justify-between px-4 bg-waPanelLight dark:bg-waPanelDark z-10 shrink-0 border-b border-waBorderLight dark:border-transparent">
                        <div className="flex items-center space-x-3">
                            <button onClick={toggleSidebar} className="md:hidden p-2 -ml-2 text-waIconLight dark:text-waIconDark hover:bg-white dark:hover:bg-gray-800 rounded-full transition-colors">
                                <Icons.Menu />
                            </button>
                            <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-[#00a884] to-[#008f6f] flex items-center justify-center text-white font-bold uppercase shadow-sm">
                                {activeChat.charAt(0)}
                            </div>
                            <div>
                                <h2 className="font-medium text-waTextLight dark:text-waTextDark text-[15px]">
                                    {activeChat}
                                </h2>
                                <p className="text-xs text-waSubTextLight dark:text-waSubTextDark">online</p>
                            </div>
                        </div>
                        <div className="flex items-center space-x-1">
                            <button onClick={() => setActiveChat(null)} className="p-2 text-waIconLight dark:text-waIconDark hover:bg-white dark:hover:bg-gray-800 rounded-full transition-colors hidden md:block" title="Close Chat">
                                <Icons.X />
                            </button>
                            <button onClick={() => setDarkMode(!darkMode)} className="p-2 text-waIconLight dark:text-waIconDark hover:bg-white dark:hover:bg-gray-800 rounded-full transition-colors" title="Toggle Theme">
                                {darkMode ? <Icons.Sun /> : <Icons.Moon />}
                            </button>
                        </div>
                    </div>

                    {/* Messages Container */}
                    <div className="flex-1 overflow-y-auto p-4 md:px-[8%] z-10 flex flex-col">
                        {messages.length === 0 && (
                            <div className="flex items-center justify-center my-4">
                                <div className="bg-[#ffeecd] dark:bg-[#182229] px-4 py-2 rounded-xl text-xs text-waSubTextLight dark:text-waSubTextDark shadow-sm text-center">
                                    Messages to this chat are secured by your gRPC backend.<br/>Say hello to {activeChat}!
                                </div>
                            </div>
                        )}
                        {messages.map((msg, i) => (
                            <MessageBubble key={msg.id || i} msg={msg} isMe={msg.username === username} />
                        ))}
                        <div ref={messagesEndRef} className="h-2 shrink-0" />
                    </div>

                    {/* Input Area */}
                    <div className="p-3 bg-waPanelLight dark:bg-waPanelDark z-10 shrink-0">
                        <form onSubmit={(e) => { setShowEmojis(false); sendMessage(e); }} className="flex items-end space-x-2 w-full relative px-2">
                            
                            <div className="relative emoji-container">
                                <button 
                                    type="button" 
                                    onClick={() => setShowEmojis(!showEmojis)} 
                                    className="p-3 text-waIconLight dark:text-waIconDark hover:text-waTextLight dark:hover:text-waTextDark transition-colors shrink-0 outline-none"
                                >
                                    <Icons.Smile />
                                </button>
                                
                                {showEmojis && (
                                    <div className="absolute bottom-16 left-0 w-[280px] md:w-[320px] max-h-64 overflow-y-auto bg-white dark:bg-[#2a3942] border border-waBorderLight dark:border-waBorderDark shadow-2xl rounded-2xl p-3 z-50">
                                        <div className="grid grid-cols-6 md:grid-cols-7 gap-2">
                                            {EXTENDED_EMOJIS.map((e, idx) => (
                                                <button 
                                                    key={idx} 
                                                    type="button" 
                                                    onClick={() => setInputText(prev => prev + e)}
                                                    className="hover:bg-waPanelLight dark:hover:bg-[#202c33] flex items-center justify-center p-2 rounded-lg text-xl transition-colors outline-none"
                                                >
                                                    {e}
                                                </button>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>

                            <input 
                                type="text" 
                                value={inputText}
                                onChange={(e) => setInputText(e.target.value)}
                                placeholder="Type a message"
                                className="flex-1 bg-white dark:bg-[#2a3942] px-4 py-3 rounded-xl text-[15px] text-waTextLight dark:text-waTextDark outline-none shadow-sm focus:ring-0 transition-all border-none placeholder-waSubTextLight dark:placeholder-waSubTextDark"
                                autoComplete="off"
                            />
                            <button 
                                type="submit" 
                                disabled={!inputText.trim()}
                                className={`p-3 rounded-full transition-all flex items-center justify-center shrink-0 ${inputText.trim() ? 'bg-[#00a884] text-white shadow-md' : 'text-waIconLight dark:text-waIconDark'}`}
                            >
                                <Icons.Send />
                            </button>
                        </form>
                    </div>
                </div>
            );
        };

        const App = () => {
            const [isJoined, setIsJoined] = useState(false);
            const [username, setUsername] = useState('');
            const [messages, setMessages] = useState([]);
            const [manualChats, setManualChats] = useState([]);
            const [lastReadTime, setLastReadTime] = useState({});
            const [lastReadSent, setLastReadSent] = useState({});
            const [inputText, setInputText] = useState('');
            const [darkMode, setDarkMode] = useState(true);
            const [showSidebar, setShowSidebar] = useState(false);
            const [activeChat, setActiveChat] = useState(null);
            const messagesEndRef = useRef(null);

            const unreadCounts = useMemo(() => {
                const counts = {};
                messages.forEach(msg => {
                    if (msg.username !== username && !msg.content.startsWith('__')) {
                        const sender = msg.username;
                        const readTime = lastReadTime[sender] || 0;
                        if (msg.timestamp > readTime && sender !== activeChat) {
                            counts[sender] = (counts[sender] || 0) + 1;
                        }
                    }
                });
                return counts;
            }, [messages, lastReadTime, activeChat, username]);

            useEffect(() => {
                if (activeChat) {
                    setLastReadTime(prev => ({ ...prev, [activeChat]: Date.now() }));
                }
            }, [messages, activeChat]);

            useEffect(() => {
                if (!isJoined) return;
                
                const sendPresence = () => {
                    const formData = new FormData();
                    formData.append('username', username);
                    formData.append('text', '__PRESENCE__');
                    fetch('/send', { method: 'POST', body: formData });
                };
                
                sendPresence();
                const interval = setInterval(sendPresence, 10000);
                return () => clearInterval(interval);
            }, [isJoined, username]);

            useEffect(() => {
                if (!activeChat) return;
                
                const msgsFromActive = messages.filter(m => m.username === activeChat && !m.content.startsWith('__'));
                if (msgsFromActive.length === 0) return;
                
                const latestMsg = msgsFromActive[msgsFromActive.length - 1];
                
                if (!lastReadSent[activeChat] || lastReadSent[activeChat] < latestMsg.timestamp) {
                    setLastReadSent(prev => ({...prev, [activeChat]: latestMsg.timestamp}));
                    
                    const formData = new FormData();
                    formData.append('username', username);
                    formData.append('text', `@${activeChat}:__READ__`);
                    fetch('/send', { method: 'POST', body: formData });
                }
            }, [activeChat, messages, username]);


            const activeProfiles = useMemo(() => {
                const profilesMap = new Map();

                manualChats.forEach(name => {
                    if (name !== username) {
                        profilesMap.set(name, { username: name, latestMsg: '' });
                    }
                });

                messages.forEach(msg => {
                    let otherUser = null;
                    let displayMsg = msg.content;
                    let isSystemMsg = msg.content.startsWith('__');

                    if (msg.username === username) {
                        if (msg.recipient && msg.recipient !== username) {
                            otherUser = msg.recipient;
                        }
                    } else {
                        if (msg.content === '__PRESENCE__') {
                            otherUser = msg.username;
                            displayMsg = 'Online';
                        } else if (msg.content === '__READ__') {
                            otherUser = msg.username;
                        } else if (msg.recipient === username) {
                            otherUser = msg.username;
                        } else if (!msg.recipient) {
                            otherUser = msg.username;
                        }
                    }

                    if (otherUser && otherUser !== username) {
                        const existing = profilesMap.get(otherUser);
                        
                        if (isSystemMsg) {
                            if (!existing) {
                                profilesMap.set(otherUser, { username: otherUser, latestMsg: msg.content === '__PRESENCE__' ? 'Online' : '' });
                            } else if (msg.content === '__PRESENCE__' && existing.latestMsg === '') {
                                profilesMap.set(otherUser, { ...existing, latestMsg: 'Online' });
                            }
                        } else {
                            if (existing) profilesMap.delete(otherUser);
                            profilesMap.set(otherUser, { username: otherUser, latestMsg: displayMsg });
                        }
                    }
                });
                return Array.from(profilesMap.values()).reverse();
            }, [messages, username, manualChats]);

            const displayedMessages = useMemo(() => {
                if (!activeChat) return [];
                return messages.filter(msg => 
                    !msg.content.startsWith('__') && (
                        (msg.username === username && msg.recipient === activeChat) || 
                        (msg.username === activeChat && msg.recipient === username) ||
                        (msg.username === activeChat && !msg.recipient) 
                    )
                );
            }, [messages, activeChat, username]);

            useEffect(() => {
                if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
                    setDarkMode(false);
                }
            }, []);

            useEffect(() => {
                if (darkMode) {
                    document.documentElement.classList.add('dark');
                } else {
                    document.documentElement.classList.remove('dark');
                }
            }, [darkMode]);

            useEffect(() => {
                if (!isJoined) return;
                
                const source = new EventSource('/stream');
                source.onmessage = function(event) {
                    try {
                        const data = JSON.parse(event.data);
                        let recipient = null;
                        let content = data.text;
                        if (data.text && data.text.startsWith('@')) {
                            const colonIndex = data.text.indexOf(':');
                            if (colonIndex > -1) {
                                recipient = data.text.substring(1, colonIndex);
                                content = data.text.substring(colonIndex + 1);
                            }
                        }

                        if (content === '__READ__') {
                            const reader = data.username;
                            setMessages(prev => prev.map(m => 
                                (m.username === username && m.recipient === reader) ? { ...m, read: true } : m
                            ));
                            return; 
                        }

                        setMessages(prev => [...prev, { 
                            id: Date.now() + Math.random(), 
                            username: data.username,
                            rawText: data.text,
                            content: content,
                            recipient: recipient,
                            timestamp: Date.now(),
                            read: false 
                        }]);
                    } catch (e) {
                        console.error("Failed to parse SSE payload:", e);
                    }
                };
                return () => source.close();
            }, [isJoined, username]);

            useEffect(() => {
                messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
            }, [displayedMessages]);

            const sendMessage = async (e) => {
                if (e) e.preventDefault();
                if (!inputText.trim() || !activeChat) return;
                
                const formattedText = `@${activeChat}:${inputText}`;
                const formData = new FormData();
                formData.append('username', username);
                formData.append('text', formattedText);
                
                setInputText('');
                await fetch('/send', { method: 'POST', body: formData });
            };

            if (!isJoined) {
                return <WelcomeScreen setUsername={setUsername} setIsJoined={setIsJoined} />;
            }

            return (
                <div className="flex h-screen w-full overflow-hidden text-gray-900 bg-white dark:bg-gray-900 font-sans">
                    <div className={`${(!activeChat || showSidebar) ? 'block' : 'hidden'} md:block w-full md:w-[350px] h-full z-20 shrink-0`}>
                        <Sidebar 
                            username={username} 
                            showSidebar={true} 
                            activeProfiles={activeProfiles}
                            activeChat={activeChat}
                            setActiveChat={setActiveChat}
                            setManualChats={setManualChats}
                            unreadCounts={unreadCounts}
                        />
                    </div>

                    <div className={`${(activeChat && !showSidebar) ? 'flex' : 'hidden'} md:flex flex-1 h-full min-w-0`}>
                        <ChatArea 
                            messages={displayedMessages}
                            username={username}
                            inputText={inputText}
                            setInputText={setInputText}
                            sendMessage={sendMessage}
                            messagesEndRef={messagesEndRef}
                            darkMode={darkMode}
                            setDarkMode={setDarkMode}
                            toggleSidebar={() => setShowSidebar(!showSidebar)}
                            activeChat={activeChat}
                            setActiveChat={setActiveChat}
                        />
                    </div>
                </div>
            );
        };

        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(<App />);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return HTML_PAGE

@app.route('/send', methods=['POST'])
def send():
    username = request.form['username']
    text = request.form['text']
    stub.SendMessage(chat_pb2.Message(username=username, text=text))
    return "OK", 200

@app.route('/stream')
def stream():
    def generate():
        responses = stub.ReceiveMessages(chat_pb2.Empty())
        for msg in responses:
            data = json.dumps({'username': msg.username, 'text': msg.text})
            yield f"data: {data}\n\n"
            
    return Response(generate(), mimetype='text/event-stream')

if __name__ == '__main__':
    app.run(port=5000, threaded=True)