// Offline Metal camera. swiftc -O Stage.swift -o stage
// stage scene.metal artwork.png width height fps samples first stop [selected frames...]
// stdout is packed BGRA8. The scene supplies shade() in linear light and optional prepare().
import Foundation
import Metal
import MetalKit

struct Problem: Error, CustomStringConvertible {
    let description: String
    init(_ message: String) { description = message }
}
func require<T>(_ result: T?, _ message: String) throws -> T {
    guard let result = result else { throw Problem(message) }
    return result
}
let header = """
#include <metal_stdlib>
using namespace metal;
struct Frame {
    uint width, height, frame, sampleIndex;
    uint samples;
    float fps, time, nominal;
};
"""
let footer = """
kernel void expose(constant Frame& c [[buffer(0)]],device const float4* sceneData [[buffer(1)]],
                   device half4* light [[buffer(2)]],device uchar4* out [[buffer(3)]],
                   texture2d<float> art [[texture(0)]],uint2 xy [[thread_position_in_grid]]) {
    uint index=xy.x+xy.y*c.width;
    float2 jitter=c.samples==1?float2(.5):fract(float2(.5)+float2(.754877666,.569840296)*float(c.sampleIndex));
    float2 uv=(float2(xy)+jitter)/float2(c.width,c.height);
    float3 rgb=max(float3(0),shade(uv,art,c,sceneData));
    if(c.sampleIndex) rgb+=float3(light[index].xyz);
    if(c.sampleIndex+1<c.samples){light[index]=half4(half3(rgb),0.h);return;}
    rgb=saturate(rgb/float(c.samples));
    float3 srgb=select(1.055*pow(rgb,float3(1./2.4))-.055,12.92*rgb,rgb<=.0031308);
    float n=fract(52.982*fract(dot(float2(xy),float2(.06711056,.00583715))+float(c.frame%97)*.13))-.5;
    out[index]=uchar4(uchar3(clamp(srgb.bgr*255.+.5+n,0.,255.)),255);
}
"""
struct Frame {
    var width, height, frame, sampleIndex, samples: UInt32
    var fps, time, nominal: Float
}
func render() throws {
    let a = CommandLine.arguments
    guard a.count>=9, let w=Int(a[3]), let h=Int(a[4]), let fps=Float(a[5]), let n=Int(a[6]),
          let start=Int(a[7]), let stop=Int(a[8]), w>0, h>0, w<=16384, h<=16384,
          fps>0, fps.isFinite, n>0, n<=256, start>=0, stop>start, stop<10_000_000 else {
        throw Problem("usage: stage scene.metal artwork.png width height fps samples first stop [selected frames...]")
    }
    let frames = a.count==9 ? Array(start..<stop) : try a.dropFirst(9).map { v -> Int in
        guard let f=Int(v), f>=start, f<stop else { throw Problem("frame outside interval: "+v) }
        return f
    }
    let gpu=try require(MTLCreateSystemDefaultDevice(),"Metal unavailable")
    let queue=try require(gpu.makeCommandQueue(),"Cannot create a command queue")
    let code=try String(contentsOfFile:a[1],encoding:.utf8)
    let lib=try gpu.makeLibrary(source:header+"\n"+code+"\n"+footer,options:nil)
    let atlas=try MTKTextureLoader(device:gpu).newTexture(URL:URL(fileURLWithPath:a[2]),options:[
        .SRGB:false, .generateMipmaps:true, .origin:MTKTextureLoader.Origin.topLeft.rawValue])
    let main=try gpu.makeComputePipelineState(function:require(lib.makeFunction(name:"expose"),"Missing expose()"))
    let prepare=try lib.makeFunction(name:"prepare").map { try gpu.makeComputePipelineState(function:$0) }
    let data=try require(gpu.makeBuffer(length:65536,options:.storageModePrivate),"Scene buffer")
    let light=try require(gpu.makeBuffer(length:w*h*8,options:.storageModePrivate),"Exposure buffer")
    let ring=try (0..<3).map{_ in try require(gpu.makeBuffer(length:w*h*4,options:.storageModeShared),"Frame buffer")}
    var pending=[MTLCommandBuffer]()
    let began=Date()
    for i in 0..<(frames.count+2) {
        try autoreleasepool {
            if i<frames.count {
                let command=try require(queue.makeCommandBuffer(),"Command buffer")
                let f=frames[i]
                for j in 0..<n {
                    let dt=((Float(j)+0.5)/Float(n)-0.5)*0.5
                    var clock=Frame(width:UInt32(w),height:UInt32(h),frame:UInt32(f),sampleIndex:UInt32(j),
                                    samples:UInt32(n),fps:fps,time:(Float(f)+dt)/fps,nominal:Float(f)/fps)
                    if let prep=prepare {
                        let e=try require(command.makeComputeCommandEncoder(),"Setup encoder")
                        e.setComputePipelineState(prep)
                        e.setBytes(&clock,length:MemoryLayout<Frame>.stride,index:0)
                        e.setBuffer(data,offset:0,index:1)
                        e.dispatchThreads(MTLSize(width:256,height:1,depth:1),threadsPerThreadgroup:MTLSize(width:64,height:1,depth:1))
                        e.endEncoding()
                    }
                    let e=try require(command.makeComputeCommandEncoder(),"Frame encoder")
                    e.setComputePipelineState(main)
                    e.setBytes(&clock,length:MemoryLayout<Frame>.stride,index:0)
                    e.setBuffer(data,offset:0,index:1)
                    e.setBuffer(light,offset:0,index:2)
                    e.setBuffer(ring[i%3],offset:0,index:3)
                    e.setTexture(atlas,index:0)
                    e.dispatchThreads(MTLSize(width:w,height:h,depth:1),threadsPerThreadgroup:MTLSize(width:16,height:16,depth:1))
                    e.endEncoding()
                }
                command.commit()
                pending.append(command)
            }
            if i>=2 {
                let cmd=pending.removeFirst()
                cmd.waitUntilCompleted()
                if let err=cmd.error { throw err }
                let buffer=ring[(i-2)%3]
                try FileHandle.standardOutput.write(contentsOf:Data(bytesNoCopy:buffer.contents(),count:w*h*4,deallocator:.none))
                if (i-2)%90==0 || i==frames.count+1 {
                    fputs(String(format:"frame %d   %.2fs\n",frames[i-2],Date().timeIntervalSince(began)),stderr)
                }
            }
        }
    }
}
do { try render() } catch {
    fputs("Stage: \(error)\n",stderr)
    exit(1)
}
